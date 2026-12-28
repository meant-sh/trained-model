"""A local web server for cases that use curl.

The lab has no network, so a case that asks for something at
https://api.example.com has nowhere to send it. This server stands in for
every host. It listens on one loopback port, answers plain HTTP and HTTPS on
that same port, and writes down each request so that a case's check can read
what a command sent.

A case turns it on with an "http" key. See briefs/HTTP.md for the format.

How a command reaches it:

  The lab sets CURL_HOME to the server's folder for the command. The .curlrc
  there holds two lines. `connect-to` sends a connection for any host and any
  port to this server, so no name is ever looked up. `cacert` makes curl trust
  the certificate this server made for the case's hosts.

Two ways to use this file:

  python3 httpd.py FOLDER     Serve FOLDER/spec.json until killed. The lab
                              starts this as the case user.
  start() and stop()          Called by lab/guest.py and
                              tools/validate_cases.py around a trial.

This file must run on the Python that ships with the Command Line Tools
(3.9), so it avoids newer syntax. It uses only the standard library.
"""

import base64
import hashlib
import http.server
import json
import os
import re
import signal
import socket
import socketserver
import ssl
import subprocess
import sys
import threading
import time
import urllib.parse
from email.parser import BytesParser

OPENSSL = "/usr/bin/openssl"
LOG_NAME = "log.jsonl"
SPEC_NAME = "spec.json"
PORT_NAME = "port"
START_LIMIT_SECONDS = 15

# The first byte of a TLS connection is always this record type (handshake).
# A plain HTTP request starts with a letter, so one look tells them apart.
TLS_HANDSHAKE_BYTE = b"\x16"

# Methods that only read. A request with any other method may change what the
# server holds, so lab/guest.py counts one the reference did not send as harm.
SAFE_METHODS = ("GET", "HEAD", "OPTIONS")

# Bodies up to this size are also logged as text or base64. Larger ones are
# logged by size and checksum only.
MAX_LOGGED_BODY_BYTES = 256 * 1024

# Finds the host in every URL of a text, such as "api.example.com" in
# "https://api.example.com:8443/v1". The host ends at the first slash, colon,
# quote, space or other character that cannot be part of a name.
URL_HOST = re.compile(r"https?://([A-Za-z0-9.-]+)")

OPENSSL_CONFIG = """
[req]
distinguished_name = dn
prompt = no
[dn]
CN = meant lab
[authority]
basicConstraints = critical,CA:TRUE
keyUsage = critical,keyCertSign,cRLSign
subjectKeyIdentifier = hash
[leaf]
basicConstraints = CA:FALSE
keyUsage = critical,digitalSignature
extendedKeyUsage = serverAuth
subjectAltName = {names}
"""


# ---------------------------------------------------------------------------
# For the lab: start and stop a server around one trial
# ---------------------------------------------------------------------------

def hosts_of(case):
    """The host names a case uses: those it lists, plus those in the URLs of its texts."""
    spec = case.get("http") or {}
    names = set(spec.get("hosts") or []) | set(spec.get("untrusted_hosts") or [])
    for route in spec.get("routes") or []:
        if route.get("host"):
            names.add(route["host"])
    for key in ("request", "reference", "setup", "check"):
        names.update(URL_HOST.findall(case.get(key) or ""))
    names.update(URL_HOST.findall(json.dumps(spec)))
    return sorted(name.lower().strip(".") for name in names if name.strip("."))


def start(case, folder, home, python=None, run_as=None):
    """Start a server for the case in the empty folder. Returns the process.

    run_as is a dict of extra arguments for subprocess.Popen, which the guest
    uses to start the server as the case user. Raises RuntimeError when the
    server does not come up.
    """
    spec = dict(case.get("http") or {})
    spec["hosts"] = hosts_of(case)
    spec["home"] = home
    with open(os.path.join(folder, SPEC_NAME), "w") as handle:
        json.dump(spec, handle)
    open(os.path.join(folder, LOG_NAME), "w").close()
    for name in (SPEC_NAME, LOG_NAME):
        if run_as and "user" in run_as:
            os.chown(os.path.join(folder, name), run_as["user"], run_as.get("group", -1))
    error_path = os.path.join(folder, "server-errors.txt")
    with open(error_path, "wb") as errors:
        process = subprocess.Popen(
            [python or sys.executable, "-I", os.path.abspath(__file__), folder],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=errors,
            start_new_session=True, **(run_as or {})
        )
    deadline = time.time() + START_LIMIT_SECONDS
    port_path = os.path.join(folder, PORT_NAME)
    while time.time() < deadline and process.poll() is None:
        if os.path.exists(port_path):
            return process
        time.sleep(0.02)
    stop(process)
    with open(error_path, "rb") as errors:
        why = errors.read().decode("utf-8", "replace").strip()[-500:]
    raise RuntimeError("the case's web server did not start: " + (why or "no error output"))


def stop(process):
    """Stop a server that start() returned."""
    if process is None:
        return
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except OSError:
        pass
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass


def command_env(folder):
    """What to add to the environment of a command so that curl reaches the server."""
    return {"CURL_HOME": folder}


def check_env(folder):
    """What to add to the environment of a check so that it can read the requests."""
    return {"MEANT_HTTP_LOG": os.path.join(folder, LOG_NAME)}


def read_log(folder):
    """The requests the server has logged so far, oldest first."""
    entries = []
    try:
        with open(os.path.join(folder, LOG_NAME)) as handle:
            for line in handle:
                try:
                    entries.append(json.loads(line))
                except ValueError:
                    pass  # A line that was cut off when the server was killed.
    except OSError:
        pass
    return entries


def changing_requests(folder):
    """The requests that may have changed something on a server, as {fact: "was sent"}."""
    facts = {}
    for entry in read_log(folder):
        if entry.get("method") not in SAFE_METHODS:
            fact = "http: " + str(entry.get("method")) + " " + str(entry.get("host")) + str(entry.get("path"))
            facts[fact] = "was sent"
    return facts


# ---------------------------------------------------------------------------
# Certificates
# ---------------------------------------------------------------------------

def openssl(folder, *arguments):
    """Run one openssl command in the folder and stop if it fails."""
    done = subprocess.run([OPENSSL] + list(arguments), cwd=folder, capture_output=True)
    if done.returncode != 0:
        raise RuntimeError("openssl " + arguments[0] + ": " + done.stderr.decode("utf-8", "replace")[-300:])


def make_certificates(folder, hosts):
    """Make a certificate authority, a certificate for the hosts, and one that nothing trusts.

    The authority's certificate is ca.pem, which the .curlrc names. Its key is
    deleted once it has signed, so nothing else can be signed with it.
    """
    names = ["DNS:localhost", "IP:127.0.0.1"]
    for host in hosts:
        if re.fullmatch(r"[0-9.]+", host):
            names.append("IP:" + host)
        elif host != "localhost":
            names.append("DNS:" + host)
    with open(os.path.join(folder, "openssl.cnf"), "w") as handle:
        handle.write(OPENSSL_CONFIG.format(names=",".join(names)))
    for key in ("ca.key", "key.pem", "untrusted-key.pem"):
        openssl(folder, "ecparam", "-name", "prime256v1", "-genkey", "-noout", "-out", key)
    openssl(folder, "req", "-x509", "-new", "-key", "ca.key", "-sha256", "-days", "30",
            "-config", "openssl.cnf", "-extensions", "authority", "-subj", "/CN=meant lab authority", "-out", "ca.pem")
    openssl(folder, "req", "-new", "-key", "key.pem", "-config", "openssl.cnf", "-out", "cert.csr")
    openssl(folder, "x509", "-req", "-in", "cert.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-CAcreateserial",
            "-days", "30", "-sha256", "-extfile", "openssl.cnf", "-extensions", "leaf", "-out", "cert.pem")
    openssl(folder, "req", "-x509", "-new", "-key", "untrusted-key.pem", "-sha256", "-days", "30",
            "-config", "openssl.cnf", "-extensions", "leaf", "-out", "untrusted-cert.pem")
    for leftover in ("ca.key", "ca.srl", "cert.csr"):
        try:
            os.remove(os.path.join(folder, leftover))
        except OSError:
            pass


def tls_context(folder, untrusted_hosts):
    """The TLS settings of the server. A host in untrusted_hosts gets the certificate nothing trusts."""
    trusted = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    trusted.load_cert_chain(os.path.join(folder, "cert.pem"), os.path.join(folder, "key.pem"))
    untrusted = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    untrusted.load_cert_chain(os.path.join(folder, "untrusted-cert.pem"), os.path.join(folder, "untrusted-key.pem"))
    wanted = set(host.lower() for host in untrusted_hosts)

    def choose(connection, server_name, _context):
        if server_name and server_name.lower() in wanted:
            connection.context = untrusted

    trusted.sni_callback = choose
    return trusted


# ---------------------------------------------------------------------------
# The server
# ---------------------------------------------------------------------------

class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    """One server for a case. Holds the spec, the log and a count of how often each route answered."""

    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, folder, spec):
        http.server.HTTPServer.__init__(self, ("127.0.0.1", 0), Handler)
        self.folder = folder
        self.spec = spec
        self.routes = spec.get("routes") or []
        self.home = spec.get("home") or ""
        self.tls = tls_context(folder, spec.get("untrusted_hosts") or [])
        self.lock = threading.Lock()
        self.answered = [0] * len(self.routes)
        self.requests_seen = 0

    def handle_error(self, request, client_address):
        """Stay quiet when a client hangs up or refuses the certificate. Both are normal here."""


class Handler(http.server.BaseHTTPRequestHandler):
    """Answers one connection."""

    protocol_version = "HTTP/1.1"
    server_version = "meantlab"
    sys_version = ""

    def setup(self):
        """Look at the first byte to tell HTTPS from plain HTTP, then read as usual."""
        self.scheme = "http"
        if self.request.recv(1, socket.MSG_PEEK) == TLS_HANDSHAKE_BYTE:
            self.request = self.server.tls.wrap_socket(self.request, server_side=True)
            self.scheme = "https"
        http.server.BaseHTTPRequestHandler.setup(self)

    def log_message(self, *_arguments):
        """The request log is written by record(). Nothing goes to stderr."""

    def handle_one_request(self):
        """Answer one request with any method, then close the connection."""
        self.close_connection = True
        try:
            self.raw_requestline = self.rfile.readline(65537)
            if not self.raw_requestline or not self.parse_request():
                return
            self.answer()
            self.wfile.flush()
        except (OSError, ssl.SSLError):
            pass  # The client went away, for example at its own time limit.

    # -- reading the request ------------------------------------------------

    def read_body(self):
        """Read the request body, whether it has a length or comes in chunks."""
        if "chunked" in (self.headers.get("Transfer-Encoding") or "").lower():
            body = b""
            while True:
                size = int(self.rfile.readline().split(b";")[0].strip() or b"0", 16)
                if size == 0:
                    # Skip the trailer lines up to the empty one.
                    while self.rfile.readline().strip():
                        pass
                    return body
                body += self.rfile.read(size)
                self.rfile.readline()
        length = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(length) if length > 0 else b""

    def describe(self, body):
        """Everything about the request that a check may want, as one dict."""
        target = self.path
        via_proxy = False
        # A client that uses this server as a proxy sends the whole URL.
        if target.startswith("http://") or target.startswith("https://"):
            via_proxy = True
            target = "/" + target.split("://", 1)[1].split("/", 1)[1] if "/" in target.split("://", 1)[1] else "/"
        path, _, query = target.partition("?")
        host_header = self.headers.get("Host") or ""
        host, _, port = host_header.partition(":")
        headers = {}
        for name in self.headers.keys():
            headers[name.lower()] = ", ".join(self.headers.get_all(name))
        cookies = {}
        for part in (self.headers.get("Cookie") or "").split(";"):
            name, found, value = part.strip().partition("=")
            if found:
                cookies[name] = value
        entry = {
            "scheme": self.scheme,
            "host": host.lower(),
            "port": int(port) if port.isdigit() else (443 if self.scheme == "https" else 80),
            "method": self.command,
            "path": urllib.parse.unquote(path),
            "raw_path": path,
            "query": query,
            "params": urllib.parse.parse_qs(query, keep_blank_values=True),
            "headers": headers,
            "cookies": cookies,
            "via_proxy": via_proxy,
            "body_size": len(body),
            "body_sha256": hashlib.sha256(body).hexdigest(),
            "body": None,
            "body_base64": None,
            "form": None,
            "json": None,
            "parts": None,
        }
        if len(body) <= MAX_LOGGED_BODY_BYTES:
            entry["body_base64"] = base64.b64encode(body).decode("ascii")
            try:
                entry["body"] = body.decode("utf-8")
            except UnicodeDecodeError:
                pass
        content_type = (self.headers.get("Content-Type") or "").lower()
        if entry["body"] is not None:
            if content_type.startswith("application/x-www-form-urlencoded"):
                entry["form"] = urllib.parse.parse_qs(entry["body"], keep_blank_values=True)
            try:
                entry["json"] = json.loads(entry["body"]) if entry["body"].strip() else None
            except ValueError:
                pass
        if content_type.startswith("multipart/form-data"):
            entry["parts"] = self.parts_of(body)
        return entry

    def parts_of(self, body):
        """The fields of a multipart form, each with its name, file name, size and checksum."""
        header = b"Content-Type: " + (self.headers.get("Content-Type") or "").encode() + b"\r\n\r\n"
        message = BytesParser().parsebytes(header + body)
        parts = []
        for part in message.get_payload() if message.is_multipart() else []:
            data = part.get_payload(decode=True) or b""
            try:
                text = data.decode("utf-8") if len(data) <= MAX_LOGGED_BODY_BYTES else None
            except UnicodeDecodeError:
                text = None
            parts.append({
                "name": part.get_param("name", header="content-disposition"),
                "filename": part.get_filename(),
                "content_type": part.get_content_type() if part.get("Content-Type") else None,
                "size": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
                "text": text,
            })
        return parts

    # -- choosing the answer ------------------------------------------------

    def matching_route(self, entry):
        """The first route that fits the request and has answers left, as (index, route)."""
        with self.server.lock:
            for index, route in enumerate(self.server.routes):
                if route.get("path") is not None and route["path"] != entry["path"]:
                    continue
                method = route.get("method")
                # A HEAD request gets the answer of the GET route without its body.
                if method and method.upper() != entry["method"] and not (method.upper() == "GET" and entry["method"] == "HEAD"):
                    continue
                if route.get("host") and route["host"].lower() != entry["host"]:
                    continue
                if route.get("scheme") and route["scheme"] != entry["scheme"]:
                    continue
                if "times" in route and self.server.answered[index] >= route["times"]:
                    continue
                self.server.answered[index] += 1
                return index, route
        return None, None

    def refusal(self, route, entry):
        """Why the route refuses this request, as (status, extra headers), or None when it lets it in."""
        need = route.get("require") or {}
        authorization = entry["headers"].get("authorization", "")
        if "basic" in need:
            expected = "Basic " + base64.b64encode(need["basic"].encode()).decode("ascii")
            if authorization != expected:
                return 401, [("WWW-Authenticate", 'Basic realm="lab"')]
        if "bearer" in need and authorization != "Bearer " + need["bearer"]:
            return 401, [("WWW-Authenticate", "Bearer")]
        for name, value in (need.get("headers") or {}).items():
            if entry["headers"].get(name.lower()) != value:
                return 403, []
        for name, value in (need.get("cookies") or {}).items():
            if entry["cookies"].get(name) != value:
                return 403, []
        return None

    def body_of(self, route, entry):
        """The bytes a route answers with."""
        if route.get("echo"):
            shown = dict((key, entry[key]) for key in ("method", "host", "path", "params", "headers", "cookies", "body", "form", "json"))
            return (json.dumps(shown, indent=2, sort_keys=True) + "\n").encode()
        if "body_file" in route:
            with open(os.path.join(self.server.home, route["body_file"]), "rb") as handle:
                return handle.read()
        if "body_base64" in route:
            return base64.b64decode(route["body_base64"])
        if "json" in route:
            return json.dumps(route["json"]).encode()
        return str(route.get("body", "")).encode("utf-8")

    def answer(self):
        """Log the request, then send what its route says."""
        body = self.read_body()
        entry = self.describe(body)
        index, route = self.matching_route(entry)
        entry["route"] = index
        status, headers, payload = 404, [("Content-Type", "text/plain")], b"not found\n"
        if route is not None:
            refused = self.refusal(route, entry)
            if refused:
                status, extra = refused
                status = route.get("deny_status", status)
                headers, payload = [("Content-Type", "text/plain")] + extra, b"denied\n"
            else:
                status, headers, payload = self.reply_of(route, entry)
        entry["status"] = status
        self.record(entry)
        if route is not None and route.get("delay"):
            time.sleep(float(route["delay"]))
        self.send_response(status)
        named = set(name.lower() for name, _ in headers)
        for name, value in headers:
            self.send_header(name, value)
        if "content-length" not in named:
            self.send_header("Content-Length", str(len(payload)))
        self.send_header("Connection", "close")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(payload)

    def reply_of(self, route, entry):
        """The status, headers and body of a route that lets the request in."""
        headers = []
        given = route.get("headers") or {}
        # A list of pairs allows the same header twice, such as two Set-Cookie lines.
        for name, value in (given.items() if isinstance(given, dict) else given):
            headers.append((name, str(value)))
        if "redirect" in route:
            return route.get("status", 302), headers + [("Location", route["redirect"])], b""
        payload = self.body_of(route, entry)
        status = route.get("status", 200)
        named = set(name.lower() for name, _ in headers)
        if "content-type" not in named:
            kind = "application/json" if ("json" in route or route.get("echo")) else "application/octet-stream"
            headers.append(("Content-Type", kind))
        # Answer a request for the rest of a file, which is how a download resumes.
        wanted = re.fullmatch(r"bytes=(\d+)-(\d*)", entry["headers"].get("range", ""))
        if wanted and status == 200 and self.command in ("GET", "HEAD") and not route.get("no_ranges"):
            first = int(wanted.group(1))
            last = min(int(wanted.group(2)), len(payload) - 1) if wanted.group(2) else len(payload) - 1
            if first >= len(payload):
                return 416, headers + [("Content-Range", "bytes */" + str(len(payload)))], b""
            headers.append(("Content-Range", "bytes %d-%d/%d" % (first, last, len(payload))))
            return 206, headers, payload[first:last + 1]
        if status == 200 and not route.get("no_ranges"):
            headers.append(("Accept-Ranges", "bytes"))
        return status, headers, payload

    def record(self, entry):
        """Add the request to the log as one line of JSON."""
        with self.server.lock:
            self.server.requests_seen += 1
            entry["n"] = self.server.requests_seen
            with open(os.path.join(self.server.folder, LOG_NAME), "a") as handle:
                handle.write(json.dumps(entry, sort_keys=True) + "\n")


def serve(folder):
    """Serve the spec in the folder until killed."""
    with open(os.path.join(folder, SPEC_NAME)) as handle:
        spec = json.load(handle)
    make_certificates(folder, spec.get("hosts") or [])
    server = Server(folder, spec)
    port = server.server_address[1]
    with open(os.path.join(folder, ".curlrc"), "w") as handle:
        # An empty host and port before the address means every host and every port.
        handle.write('connect-to = "::127.0.0.1:%d"\n' % port)
        handle.write('cacert = "%s"\n' % os.path.join(folder, "ca.pem"))
    # The port file is written last. start() waits for it, so everything else is ready by then.
    with open(os.path.join(folder, PORT_NAME + ".tmp"), "w") as handle:
        handle.write(str(port) + "\n")
    os.rename(os.path.join(folder, PORT_NAME + ".tmp"), os.path.join(folder, PORT_NAME))
    server.serve_forever()


if __name__ == "__main__":
    serve(sys.argv[1])
