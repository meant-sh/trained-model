"""Shared helpers for the pwebdev case generator."""
import os

CASES = []


def W(path, text):
    """Shell that writes text to path, creating its folder."""
    d = os.path.dirname(path)
    mk = f"mkdir -p '{d}'\n" if d else ""
    if not text.endswith("\n"):
        text += "\n"
    return f"{mk}cat > '{path}' <<'EOF_W'\n{text}EOF_W\n"


def lines(n, prefix="line"):
    """n numbered lines of text."""
    return "".join(f"{prefix} {i}\n" for i in range(1, n + 1))


def big(path, size):
    """Shell that makes a file of exactly size bytes."""
    d = os.path.dirname(path)
    mk = f"mkdir -p '{d}'\n" if d else ""
    return f"{mk}yes abcdefghi | head -c {size} > '{path}'\n"


def day(n, hour=10):
    return f"2026-03-{n:02d}T{hour:02d}:00:00+0000"


def ci(msg, d, add="git add -A", author=None, hour=10):
    """Shell that stages (by default everything) and commits with a fixed date."""
    a = f"GIT_AUTHOR_NAME='{author}' GIT_AUTHOR_EMAIL='{author.split()[0].lower()}@example.com' " if author else ""
    pre = f"{add}\n" if add else ""
    return f"{pre}{a}GIT_AUTHOR_DATE='{day(d, hour)}' GIT_COMMITTER_DATE='{day(d, hour)}' git commit -q -m '{msg}'\n"


INIT = "git init -q -b main\n"
IGNORE = W(".gitignore", "dist/\nnode_modules/\n.env\n*.log\n")
DIRT = W(".env", "API_KEY=sk-local-123\nPORT=3000\n") + W("dist/bundle.js", "console.log('built');\n") + W("node_modules/leftpad/index.js", "module.exports = (s) => s;\n")


def shop(dirt=True):
    s = "set -e\n" + INIT + IGNORE + W("README.md", "# Shop\n\nA tiny shop front.\n") + W("package.json", '{\n  "name": "shop",\n  "version": "0.3.0"\n}\n')
    s += ci("Initial commit", 1)
    s += W("src/app.js", "import { total } from './cart.js';\nconsole.log(total([1, 2]));\n")
    s += W("src/cart.js", "import { formatPrice } from './utils/money.js';\nexport const total = (items) => formatPrice(items.length * 9.5);\n")
    s += W("src/utils/money.js", "export const formatPrice = (n) => '$' + n.toFixed(2);\n")
    s += W("tests/cart.test.js", "import { total } from '../src/cart.js';\nconsole.assert(total([1]) === '$9.50');\n")
    s += ci("Add cart module", 2)
    s += W("public/index.html", "<!doctype html>\n<title>Shop</title>\n<link rel=\"stylesheet\" href=\"styles.css\">\n<div id=\"app\"></div>\n")
    s += W("public/styles.css", "body { margin: 0; }\n.cart { color: #222; }\n")
    s += ci("Add landing page", 3)
    return s + (DIRT if dirt else "")


def blog(dirt=True):
    s = "set -e\n" + INIT + IGNORE + W("README.md", "# Blog\n\nStatic blog engine.\n") + W("config/settings.json", '{\n  "title": "My Blog",\n  "perPage": 10\n}\n')
    s += ci("Initial commit", 1)
    s += W("src/main.js", "import { route } from './router.js';\nroute(location.pathname);\n")
    s += W("src/router.js", "import { list } from './posts.js';\nexport const route = (path) => path === '/' ? list() : null;\n")
    s += W("src/posts.js", "export const list = () => ['hello-world', 'second-post'];\n")
    s += W("tests/router.test.js", "import { route } from '../src/router.js';\nconsole.assert(route('/').length === 2);\n")
    s += ci("Add router and posts", 2)
    s += W("public/index.html", "<!doctype html>\n<title>Blog</title>\n<link rel=\"stylesheet\" href=\"theme.css\">\n<main></main>\n")
    s += W("public/theme.css", "body { font-family: serif; }\nmain { max-width: 40em; }\n")
    s += ci("Add theme", 3)
    return s + (DIRT if dirt else "")


def notes(dirt=True):
    s = "set -e\n" + INIT + IGNORE + W("README.md", "# Notes\n\nNote taking app.\n")
    s += ci("Initial commit", 1)
    s += W("src/index.js", "import { login } from './auth.js';\nimport { load } from './store.js';\nlogin().then(load);\n")
    s += W("src/auth.js", "export const login = async () => ({ user: 'sam' });\n")
    s += W("src/store.js", "export const load = () => JSON.parse(localStorage.notes || '[]');\n")
    s += W("tests/store.test.js", "import { load } from '../src/store.js';\nconsole.assert(Array.isArray(load()));\n")
    s += ci("Add auth and store", 2)
    s += W("src/header.js", "export const header = () => '<header>Notes</header>';\n")
    s += W("public/index.html", "<!doctype html>\n<title>Notes</title>\n<link rel=\"stylesheet\" href=\"app.css\">\n")
    s += W("public/app.css", "header { height: 48px; }\n")
    s += ci("Add header", 3)
    return s + (DIRT if dirt else "")


PRE = r'''O="$MEANT_STDOUT"
norm() { sed -e 's|//*|/|g' -e 's|^\./||' "$O" }
has() { norm | grep -qF -- "$1" }
hasnt() { ! norm | grep -qF -- "$1" }
numis() { [[ "$(tr -d '[:space:]' < "$O")" == "$1" ]] }
ln() { norm | grep -nF -- "$1" | head -n 1 | cut -d: -f1 }
before() { local a=$(ln "$1") b=$(ln "$2"); [[ -n "$a" && -n "$b" && "$a" -lt "$b" ]] }
sums() { ( cd "$HOME/work" && shasum -s -c "$HOME/.expected/sums" ) }
'''


def chk(*ls):
    """Check script: every line must succeed."""
    return PRE + "".join(f"{l} || exit 1\n" for l in ls) + "exit 0\n"


def snap(*files):
    """Setup shell that records checksums of files that must not change."""
    q = " ".join(f"'{f}'" for f in files)
    return f'mkdir -p "$HOME/.expected"\nshasum {q} > "$HOME/.expected/sums"\n'


def case(cat, req, setup, ref, check, kind, wrong, alt):
    CASES.append(dict(category=cat, request=req, setup=setup, reference=ref, check=check, kind=kind, wrong=wrong, alt=alt))
