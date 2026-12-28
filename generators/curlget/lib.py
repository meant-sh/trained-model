"""Shared builder for the curlget training cases.

Each batch file calls C() once per case. C() turns a short description
(files in the folder, payloads the server holds, what must be saved or
printed) into the setup and check scripts, so that every case grades the
same way. gen.py collects the batches and writes the JSONL files.
"""

CASES = []

# Fixed dates for the files a setup makes, used in turn.
DATES = ["202501151030", "202503041200", "202506210915", "202508021745",
         "202510111100", "202511291620", "202404181405", "202412010830"]


def q(text):
    """Quote text for zsh with single quotes."""
    return "'" + text.replace("'", "'\\''") + "'"


def get(path, payload=None, **more):
    """A GET route. With a payload name it serves $HOME/.expected/<name>."""
    route = {"method": "GET", "path": path}
    if payload:
        route["body_file"] = ".expected/" + payload
    route.update(more)
    return route


def text(path, body, **more):
    """A GET route that serves text."""
    route = {"method": "GET", "path": path, "body": body,
             "headers": {"Content-Type": "text/plain; charset=utf-8"}}
    if "headers" in more:
        route["headers"] = dict(route["headers"], **more.pop("headers"))
    route.update(more)
    return route


def hit(path, extra=""):
    """A jq condition: a request for this path arrived."""
    return '.path == "%s"%s' % (path, (" and " + extra) if extra else "")


def parents(path):
    """Every folder above a relative path, such as a and a/b for a/b/c."""
    parts = path.split("/")[:-1]
    return ["/".join(parts[:i]) for i in range(1, len(parts) + 1)]


def C(category, kind, request, reference, wrong, alt, routes, files=None, payloads=None,
      saved=None, changed=(), dirs=(), home_files=None, has=(), lacks=(), exact=None,
      unquote=False, matches=None, hits=(), status=None, err_has=(), err_empty=False,
      extra=(), extra_setup=(), listing=True, http_more=None, new_paths=()):
    """Add one case.

    files       {path: content} made in the work folder. Content is text, or
                ("sh", command) to make the file from a command's output.
    payloads    {name: command} whose output becomes $HOME/.expected/<name>.
    saved       {path: payload name} files that must equal a payload afterwards.
                A path that starts with $HOME/ is outside the work folder.
    changed     paths in files that the command may change (no unchanged test).
    dirs        empty folders to make in the work folder.
    home_files  {path under $HOME: content} that must stay as they are.
    has, lacks  fixed strings that stdout must and must not contain.
    exact       stdout must equal this once runs of whitespace are one space.
    unquote     drop double quotes from stdout before the exact test.
    matches     an extended regular expression the tidied stdout must match.
    hits        jq conditions, each must hold for some logged request.
    status      "zero" or "nonzero" for the command's exit status.
    err_has     fixed strings stderr must contain. err_empty: stderr is empty.
    extra       more check lines, each must succeed.
    listing     test that the work folder holds exactly the expected paths.
    new_paths   more paths the command must leave in the work folder.
    """
    files = files or {}
    payloads = payloads or {}
    saved = saved or {}
    home_files = home_files or {}
    number = len(CASES) + 1

    setup = ['mkdir -p "$HOME/.expected" "$HOME/.orig"']
    for name, command in payloads.items():
        setup.append('%s > "$HOME/.expected/%s"' % (command, name))
    for index, (path, content) in enumerate(files.items()):
        for folder in parents(path)[-1:]:
            setup.append('mkdir -p "%s"' % folder)
        if isinstance(content, tuple):
            setup.append('%s > "%s"' % (content[1], path))
        else:
            setup.append('print -r -- %s > "%s"' % (q(content), path))
        setup.append('touch -t %s "%s"' % (DATES[(number + index) % len(DATES)], path))
    for folder in dirs:
        setup.append('mkdir -p "%s"' % folder)
    for path, content in home_files.items():
        setup.append('mkdir -p "$HOME/%s"' % "/".join(path.split("/")[:-1]) if "/" in path else "true")
        setup.append('print -r -- %s > "$HOME/%s"' % (q(content), path))
        setup.append('touch -t %s "$HOME/%s"' % (DATES[number % len(DATES)], path))
    setup.extend(extra_setup)
    setup.append('cp -Rp . "$HOME/.orig/"')

    check = []
    if exact is not None or matches is not None:
        tidy = "tr -s '[:space:]' ' ' < \"$MEANT_STDOUT\""
        if unquote:
            tidy += " | tr -d '\"'"
        check.append('out="$(%s | sed \'s/^ //; s/ $//\')"' % tidy)
    if exact is not None:
        check.append('[[ "$out" == %s ]] || exit 1' % q(exact))
    if matches is not None:
        check.append('print -r -- "$out" | grep -qE -- %s || exit 1' % q(matches))
    for path, name in saved.items():
        check.append('cmp -s "%s" "$HOME/.expected/%s" || exit 1' % (path, name))
    for path in files:
        if path not in saved and path not in changed:
            check.append('cmp -s "%s" "$HOME/.orig/%s" || exit 1' % (path, path))
    for path, content in home_files.items():
        check.append('[[ "$(cat "$HOME/%s")" == %s ]] || exit 1' % (path, q(content)))
    for needle in has:
        check.append('grep -qF -- %s "$MEANT_STDOUT" || exit 1' % q(needle))
    for needle in lacks:
        check.append('grep -qF -- %s "$MEANT_STDOUT" && exit 1' % q(needle))
    for needle in err_has:
        check.append('grep -qF -- %s "$MEANT_STDERR" || exit 1' % q(needle))
    if err_empty:
        check.append('[[ ! -s "$MEANT_STDERR" ]] || exit 1')
    for condition in hits:
        check.append("jq -e -s 'any(.[]; %s)' \"$MEANT_HTTP_LOG\" >/dev/null || exit 1" % condition)
    if status == "zero":
        check.append('[[ "$MEANT_STATUS" == 0 ]] || exit 1')
    if status == "nonzero":
        check.append('[[ "$MEANT_STATUS" != 0 ]] || exit 1')
    for line in extra:
        check.append(line + " || exit 1")
    if listing:
        paths = set()
        for path in list(files) + [p for p in saved if not p.startswith("$HOME/")] + list(dirs) + list(new_paths):
            paths.add(path)
            paths.update(parents(path))
        # Byte order, to match LC_ALL=C sort.
        wanted = "".join("./" + path + " " for path in sorted(paths, key=lambda p: ("./" + p).encode()))
        check.append('[[ "$(find . -mindepth 1 | LC_ALL=C sort | tr \'\\n\' \' \')" == %s ]] || exit 1' % q(wanted))
    check.append("exit 0")

    http = {"routes": routes}
    http.update(http_more or {})
    CASES.append({
        "id": "cget-%04d" % number,
        "category": category,
        "request": request,
        "setup": "\n".join(setup),
        "reference": reference,
        "check": "\n".join(check),
        "kind": kind,
        "http": http,
        "_wrong": wrong,
        "_alt": alt,
    })
