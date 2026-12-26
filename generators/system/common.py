"""Shared helpers for the system case generator."""

CASES = []

O = '"$MEANT_STDOUT"'


def C(cat, req, setup, ref, check, kind, wrong, alt):
    """Register one case with a wrong answer and an alternative right answer."""
    CASES.append(dict(
        category=cat, request=req, setup=setup.strip("\n"), reference=ref,
        check=check.strip("\n").replace("@O", O), kind=kind, wrong=wrong, alt=alt,
    ))


PRE = 'mkdir -p "$HOME/bin" "$HOME/.expected"\n'


def start(name, n=1, secs=240, src="/bin/sleep", gap=None):
    """zsh that starts n copies of a renamed sleep and records their pids."""
    s = f'pkill -9 -u "$(id -u)" -x {name} 2>/dev/null\nln -sf {src} "$HOME/bin/{name}"\n'
    for i in range(n):
        s += f'nohup "$HOME/bin/{name}" {secs} >/dev/null 2>&1 </dev/null &\necho $! >> "$HOME/.expected/{name}.pids"\n'
        if gap and i < n - 1:
            s += f"sleep {gap}\n"
    return s


def watchdog(name, secs=200):
    """zsh that kills the recorded pids later, only if they still carry the name."""
    return (
        f'for p in $(cat "$HOME/.expected/{name}.pids"); do '
        f"nohup /bin/zsh -c 'sleep {secs}; [[ \"$(ps -o comm= -p '$p')\" == */{name} ]] && kill -9 '$p >/dev/null 2>&1 </dev/null & done\n"
    )


CHK = r'''gone() { local i; for i in {1..40}; do kill -0 $1 2>/dev/null || return 0; sleep 0.1; done; return 1 }
alive() { kill -0 $1 2>/dev/null }
pids() { cat "$HOME/.expected/$1.pids" }
'''
