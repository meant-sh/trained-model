"""Run one setup and one command the way validate_cases.py does, and show the output.

Usage: python3 try.py SETUP_FILE 'command' ['command' ...]
Everything runs in a throwaway directory with HOME inside it.
"""
import os, shutil, subprocess, sys, tempfile

PATH = "/usr/bin:/bin:/usr/sbin:/sbin"


def run(script, home):
    env = {"HOME": home, "PATH": PATH, "LANG": "en_US.UTF-8", "TMPDIR": os.path.join(home, ".tmp"),
           "USER": "user", "LOGNAME": "user", "SHELL": "/bin/zsh", "GIT_CONFIG_NOSYSTEM": "1"}
    return subprocess.run(["/bin/zsh", "-c", script], cwd=os.path.join(home, "work"), env=env,
                          stdin=subprocess.DEVNULL, capture_output=True, timeout=20)


setup = open(sys.argv[1]).read()
for command in sys.argv[2:]:
    root = tempfile.mkdtemp(prefix="meant-try-")
    home = os.path.join(root, "home")
    os.makedirs(os.path.join(home, "work"))
    os.makedirs(os.path.join(home, ".tmp"))
    run(setup, home)
    done = run(command, home)
    print("$", command)
    print(repr(done.stdout.decode()), "| err:", done.stderr.decode().strip(), "| status", done.returncode)
    shutil.rmtree(root, ignore_errors=True)
