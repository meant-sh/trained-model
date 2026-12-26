"""Setup scripts (zsh) for the githist cases. Each one builds a small repo with fixed authors and dates."""

# Shared helpers: ci commits as a named person on a fixed date, w writes lines to a file.
HELPERS = r'''ci() { GIT_AUTHOR_NAME=$1 GIT_AUTHOR_EMAIL=$2 GIT_COMMITTER_NAME=$1 GIT_COMMITTER_EMAIL=$2 GIT_AUTHOR_DATE=$3 GIT_COMMITTER_DATE=$3 git commit -q -m "$4" }
w() { printf '%s\n' "${@:2}" > "$1" }
'''

SHOP = HELPERS + r'''priya=('Priya Nair' priya@shop.test)
tomas=('Tomas Oliveira' tomas@shop.test)
mei=('Mei Tanaka' mei@shop.test)
luca=('Luca Brandt' luca.brandt@shop.test)
git init -q -b main
mkdir -p src legacy docs
w README.md '# Shop' '' 'A small shop backend.'
w src/cart.py 'def add_item(cart, item):' '    cart.append(item)' '    return cart' '' 'def total(cart):' '    return sum(i.price for i in cart)'
w legacy/old_api.py 'def old_checkout():' '    pass'
git add -A; ci $priya 2025-01-06T12:00:00+0000 'Initial import of the shop code'
w src/checkout.py 'def checkout(cart):' '    pay(total(cart))' '    return "ok"'
git add -A; ci $tomas 2025-01-08T14:30:00+0000 'Add checkout flow'
w src/tax.py 'RATE = 0.2' '' 'def tax(amount):' '    return amount * RATE'
git add -A; ci $priya 2025-01-15T13:00:00+0000 'Add tax calculation'
git tag v1.0.0
w src/tax.py 'RATE = 0.2' '' 'def tax(amount):' '    return round(amount * RATE, 2)'
git add -A; ci $mei 2025-02-03T12:15:00+0000 'Fix rounding bug in tax'
w src/cart.py 'def add_item(cart, item):' '    cart.append(item)' '    return cart' '' 'def total(cart):' '    return sum(i.price for i in cart)' '' 'def apply_coupon(cart, code):' '    return total(cart) * 0.9'
git add -A; ci $tomas 2025-02-10T14:00:00+0000 'Add coupon support to cart'
git rm -q legacy/old_api.py
ci $mei 2025-02-20T12:30:00+0000 'Remove legacy API'
git tag v1.1.0
w 'docs/release notes.md' 'Tag, build, upload.'
git add -A; ci $priya 2025-03-04T13:00:00+0000 'Document the release process'
w src/cart.py 'def add_item(cart, item):' '    cart.append(item)' '    return cart' '' 'def total(cart):' '    return sum(i.price for i in cart)' '' 'def apply_coupon(cart, code):' '    if not code:' '        return total(cart)' '    return total(cart) * 0.9'
git add -A; ci $tomas 2025-03-12T12:00:00+0000 'Fix cart total when coupon is empty'
w src/checkout.py 'RETRY_LIMIT = 3' '' 'def checkout(cart):' '    pay(total(cart), retries=RETRY_LIMIT)' '    return "ok"'
git add -A; ci $mei 2025-03-18T15:00:00+0000 'Add retries to checkout'
git tag v1.2.0
w src/cart.py 'def add_item(cart, item):' '    cart.append(item)' '    return cart' '' 'def total(cart):' '    return sum(i.price for i in cart)' '' 'def apply_coupon(cart, code):' '    if not code:' '        return total(cart)' '    return total(cart) * 0.9' '' 'def is_empty(cart):' '    return len(cart) == 0'
git add -A; ci $mei 2025-04-02T12:10:00+0000 'Refactor cart into smaller functions'
w README.md '# Shop' '' 'A small shop backend.' '' '## Setup' '' 'Run make install.'
git add -A; ci $priya 2025-04-09T12:45:00+0000 'Update README with setup steps'
w src/checkout.py 'RETRY_LIMIT = 5' '' 'def checkout(cart):' '    pay(total(cart), retries=RETRY_LIMIT)' '    return "ok"'
git add -A; ci $luca 2025-04-21T14:05:00+0000 'Raise the checkout retry limit'
'''

API = HELPERS + r'''mg() { GIT_AUTHOR_NAME=$1 GIT_AUTHOR_EMAIL=$2 GIT_COMMITTER_NAME=$1 GIT_COMMITTER_EMAIL=$2 GIT_AUTHOR_DATE=$3 GIT_COMMITTER_DATE=$3 git merge -q --no-ff -m "Merge branch '$4'" "$4" }
ana=('Ana Petrov' ana@api.test)
ben=('Ben Okafor' ben@api.test)
chidi=('Chidi Mensah' chidi@api.test)
dara=('Dara Lindqvist' dara@api.test)
git init -q -b main
w server.go 'package main' '' 'func serve() {' '	listen(8080)' '}'
w README.md '# API' '' 'version 2.0'
git add -A; ci $ana 2025-05-05T12:00:00+0000 'Start the API server'
w health.go 'package main' '' 'func health() string { return "ok" }'
git add -A; ci $ben 2025-05-07T12:00:00+0000 'Add health endpoint'
git branch experiment/cache
git checkout -q -b feature/login
w login.go 'package main' '' 'func login(user, pass string) bool { return check(user, pass) }'
git add -A; ci $chidi 2025-05-09T12:00:00+0000 'Add login handler'
w login.go 'package main' '' 'func login(user, pass string) bool { return check(user, bcrypt(pass)) }'
git add -A; ci $chidi 2025-05-12T12:00:00+0000 'Hash passwords with bcrypt'
git checkout -q main
w server.go 'package main' '' 'func serve() {' '	logRequests()' '	listen(8080)' '}'
git add -A; ci $ana 2025-05-13T12:00:00+0000 'Add request logging'
mg $ana 2025-05-14T12:00:00+0000 feature/login
git tag v2.0
git checkout -q -b hotfix/crash
w server.go 'package main' '' 'func serve() {' '	logRequests()' '	if body == nil { return }' '	listen(8080)' '}'
git add -A; ci $ben 2025-05-15T12:00:00+0000 'Fix nil pointer on empty body'
git checkout -q main
git checkout -q -b feature/search
w search.go 'package main' '' 'func search(q string) []string { return find(q) }'
git add -A; ci $dara 2025-05-16T12:00:00+0000 'Add search endpoint'
w search.go 'package main' '' 'func search(q string, page int) []string { return find(q)[page*20:] }'
git add -A; ci $dara 2025-05-19T12:00:00+0000 'Paginate search results'
git checkout -q main
mg $ben 2025-05-17T12:00:00+0000 hotfix/crash
w README.md '# API' '' 'version 2.1'
git add -A; ci $ben 2025-05-20T12:00:00+0000 'Bump version to 2.1'
git tag v2.1
git checkout -q experiment/cache
w cache.go 'package main' '' 'var cache = map[string]string{}'
git add -A; ci $dara 2025-05-08T12:00:00+0000 'Try an in-memory cache'
git checkout -q main
'''

API_ON_SEARCH = API + "git checkout -q feature/search\n"

SYNC = HELPERS + r'''ravi=('Ravi Shah' ravi@ledger.test)
yuki=('Yuki Arai' yuki@ledger.test)
elena=('Elena Rossi' elena@ledger.test)
git init -q --bare -b main "$HOME/remotes/origin.git"
git init -q --bare -b main "$HOME/remotes/backup.git"
git init -q -b main "$HOME/seed"
cd "$HOME/seed"
git remote add origin "$HOME/remotes/origin.git"
w ledger.txt 'ledger v1'
git add -A; ci $ravi 2025-07-01T12:00:00+0000 'Create the ledger'
w export.sh 'cat ledger.txt'
git add -A; ci $ravi 2025-07-02T12:00:00+0000 'Add an export script'
git push -q origin main
git checkout -q -b dev
w charts.txt 'bar chart'
git add -A; ci $yuki 2025-07-03T12:00:00+0000 'Prototype the charts'
git push -q origin dev
git checkout -q -b release-3 main
git push -q origin release-3
git checkout -q main
cd "$HOME/work"
git clone -q "$HOME/remotes/origin.git" .
git remote add backup "$HOME/remotes/backup.git"
cd "$HOME/seed"
w ledger.txt 'ledger v2'
w CHANGELOG.md 'v2 format'
git add -A; ci $yuki 2025-07-08T12:00:00+0000 'Switch the ledger to v2 format'
git push -q origin main
cd "$HOME/work"
w totals.sh 'awk "{s+=\$2} END {print s}" ledger.txt'
git add -A; ci $elena 2025-07-05T12:00:00+0000 'Add monthly totals'
w totals.sh 'awk "{s+=\$2} END {printf \"%.2f\\n\", s}" ledger.txt'
git add -A; ci $elena 2025-07-06T12:00:00+0000 'Round totals to cents'
w README.md 'Run totals.sh for monthly totals.'
git add -A; ci $elena 2025-07-07T12:00:00+0000 'Explain totals in the README'
git fetch -q origin
git branch -q scratch
git branch -q --track wip origin/dev
'''

SYNC_ON_WIP = SYNC + "git checkout -q wip\n"

SITE = HELPERS + r'''hana=('Hana Kim' hana@site.test)
git init -q -b main
mkdir css js notes build
w .gitignore '*.log' 'build/' '.env'
w index.html '<html>' '<head><title>Site</title></head>' '<body>' '<h1>Welcome</h1>' '<p>Hello</p>' '</body>' '</html>'
w css/style.css 'body { margin: 0; }' 'h1 { color: navy; }'
w css/theme.css ':root { --bg: white; }'
w footer.html '<footer>2025</footer>'
w js/app.js 'function init() {' '  console.log("start");' '}' 'init();'
w 'notes/todo list.md' '- ship it'
w old.html '<p>old</p>'
git add -A; ci $hana 2025-06-02T12:00:00+0000 'Build the first version of the site'
w footer.html '<footer>2025 Example Ltd</footer>'
GIT_AUTHOR_DATE=2025-06-03T12:00:00+0000 GIT_COMMITTER_DATE=2025-06-03T12:00:00+0000 git stash push -q -m 'half-done footer'
w css/theme.css ':root { --bg: black; }'
GIT_AUTHOR_DATE=2025-06-04T12:00:00+0000 GIT_COMMITTER_DATE=2025-06-04T12:00:00+0000 git stash push -q -m 'dark mode toggle'
w css/style.css 'body { margin: 0; }' 'h1 { color: teal; }'
w about.html '<h1>About</h1>'
w index.html '<html>' '<head><title>My Site</title></head>' '<body>' '<h1>Welcome</h1>' '<p>Hello</p>' '</body>' '</html>'
git add css/style.css about.html index.html
w index.html '<html>' '<head><title>My Site</title></head>' '<body>' '<h1>Welcome</h1>' '<p>Hello again</p>' '</body>' '</html>'
w js/app.js 'function init() {' '  console.log("boot");' '  load();' '}' 'function load() {}' 'init();'
rm old.html
w draft.txt 'draft'
w 'notes/ideas v2.md' '- carousel'
w debug.log 'trace'
w build/out.js 'bundle'
w .env 'TOKEN=abc'
'''

TAGS = HELPERS + r'''omar=('Omar Farouk' omar@lib.test)
git init -q -b main
w parser.c 'int parse(void) { return 0; }'
git add -A; ci $omar 2024-09-02T12:00:00+0000 'Create parser module'
git tag v1.2.0
w tokenizer.c 'int next(int i) { return i + 1; }'
git add -A; ci $omar 2024-09-20T12:00:00+0000 'Fix off-by-one in tokenizer'
git tag v1.2.1
w retry.c 'int retry(int n) { return n - 1; }'
git add -A; ci $omar 2024-10-11T12:00:00+0000 'Add retry helper'
w parser.c 'int parse(void) { return fast(); }'
git add -A; ci $omar 2024-10-25T12:00:00+0000 'Speed up parsing of long lines'
git tag v1.9.0
w parser.c 'int parse(void) { return fast_crlf(); }'
git add -A; ci $omar 2024-11-15T12:00:00+0000 'Support CRLF input'
git tag v1.10.0
git rm -q tokenizer.c
ci $omar 2025-01-10T12:00:00+0000 'Drop the old tokenizer API'
GIT_COMMITTER_NAME='Noor Haddad' GIT_COMMITTER_EMAIL=noor@lib.test GIT_COMMITTER_DATE=2025-01-12T12:00:00+0000 git tag -a v2.0.0 -m 'Second major release'
w stream.c 'int stream(void) { return 1; }'
git add -A; ci $omar 2025-02-14T12:00:00+0000 'Add streaming mode'
git tag nightly
'''

BLOG = HELPERS + r'''ines=('Ines Ferreira' ines@blog.test)
kofi=('Kofi Boateng' kofi@blog.test)
astrid=('Astrid Nilsson' astrid@blog.test)
git init -q -b main
mkdir lib posts config
w lib/draw.rb 'def draw(page)' '  header(page)' '  body(page)' 'end' '' 'def header(page)' '  puts page.title' 'end'
w posts/hello.md '---' 'title: Hello' 'draft: true' '---' 'First post.'
w config/secrets.yml 'api_key: test-123' 'region: us-east-1'
git add -A; ci $ines 2024-11-04T12:00:00+0000 'Start the blog engine'
w lib/draw.rb '# TODO: cache pages' 'def draw(page)' '  header(page)' '  body(page)' '  legacy_render(page)' 'end' '' 'def header(page)' '  puts page.title' 'end'
git add -A; ci $kofi 2024-11-18T12:00:00+0000 'Render pages through the legacy path'
w config/secrets.yml 'api_key: test-123' 'region: eu-west-1'
git add -A; ci $astrid 2024-12-03T12:00:00+0000 'Move the bucket to Europe'
git mv lib/draw.rb lib/render.rb
ci $astrid 2024-12-20T12:00:00+0000 'Rename draw to render'
w lib/render.rb '# TODO: cache rendered pages' 'def draw(page)' '  header(page)' '  body(page)' 'end' '' 'def header(page)' '  puts page.title' 'end'
git add -A; ci $kofi 2025-01-08T12:00:00+0000 'Stop using the legacy renderer'
git rm -q config/secrets.yml
ci $astrid 2025-01-22T12:00:00+0000 'Take secrets out of the repo'
w posts/hello.md '---' 'title: Hello' 'draft: false' '---' 'First post.' 'More soon.'
w posts/second.md '---' 'title: Second' '---'
git add -A; ci $ines 2025-02-05T12:00:00+0000 'Publish the first two posts'
w lib/render.rb '# TODO: cache rendered pages' 'def draw(page)' '  header(page)' '  body(page)' 'end' '' 'def header(page)' '  puts page.title' 'end' '' 'def footer(page)' '  puts "(c) blog"' 'end'
git add -A; ci $kofi 2025-02-19T12:00:00+0000 'Add a footer to every page'
w lib/render.rb '# TODO: cache rendered pages' 'def draw(page)' '  header(page)' '  body(page)' 'end' '' 'def header(page)' '  puts escape(page.title)' 'end' '' 'def footer(page)' '  puts "(c) blog"' 'end'
git add -A; ci $kofi 2025-03-03T12:00:00+0000 'Escape HTML in titles'
'''

# Dates here are relative to the day the case runs, because the requests say "yesterday" and "today".
RECENT = HELPERS + r'''ago() { date -v"$1" +"%Y-%m-%dT$2" }
jo=('Jo Whitfield' jo@import.test)
sven=('Sven Aaltonen' sven@import.test)
git init -q -b main
w README.md 'importer'
git add -A; ci $jo "$(ago -30d 12:00:00)" 'Sketch the importer'
w reader.py 'def read(): pass'
git add -A; ci $sven "$(ago -10d 12:00:00)" 'Read files in chunks'
w cli.py 'DRY_RUN = False'
git add -A; ci $jo "$(ago -5d 12:00:00)" 'Add a dry-run flag'
w csvparse.py 'def headers(): pass'
git add -A; ci $jo "$(ago -1d 09:15:00)" 'Parse CSV headers'
w csvparse.py 'def headers(): pass' 'def quoted(): pass'
w quotes.py 'Q = 34'
git add -A; ci $sven "$(ago -1d 15:40:00)" 'Handle quoted fields'
w progress.py 'def bar(): pass'
git add -A; ci $jo "$(date +%Y-%m-%dT00:00:01)" 'Add a progress bar'
'''

GAME = HELPERS + r'''git init -q -b main
mkdir assets src build
w .gitignore 'build/'
dd if=/dev/zero of='assets/hero banner.png' bs=1k count=300 2>/dev/null
dd if=/dev/zero of=assets/logo.png bs=1k count=120 2>/dev/null
w src/main.c 'int main(void) { return 0; }'
w src/util.c 'int util(void) { return 1; }'
w README.md '# Game'
w Makefile 'all:'
git add -A; ci 'Lior Ben-David' lior@game.test 2025-08-11T12:00:00+0000 'Import the game assets'
dd if=/dev/zero of=build/blob.bin bs=1k count=2048 2>/dev/null
dd if=/dev/zero of=assets/raw-scan.tiff bs=1k count=900 2>/dev/null
w notes.txt 'remember to compress the banner'
dd if=/dev/zero of=.git/lfs-cache.bin bs=1m count=5 2>/dev/null
'''

# The repo root is $HOME, one level above the folder the command runs in.
ROOT_ABOVE = HELPERS + r'''git -C "$HOME" init -q -b main
mkdir -p app/models
w app/models/user.rb 'class User; end'
w "$HOME/Gemfile" 'source "https://rubygems.org"'
git -C "$HOME" add work Gemfile
ci 'Wanjiru Kamau' wanjiru@app.test 2025-09-01T12:00:00+0000 'Start the app'
'''

# A second repo lives inside the first one, at vendor/lib.
ROOT_NESTED = HELPERS + r'''git init -q -b main
w main.c 'int main(void) { return 0; }'
git add -A; ci 'Wanjiru Kamau' wanjiru@app.test 2025-09-01T12:00:00+0000 'Start the app'
mkdir -p vendor/lib
git -C vendor/lib init -q -b main
w vendor/lib/util.c 'int util(void) { return 1; }'
cd vendor/lib
git add -A; ci 'Pavel Novak' pavel@lib.test 2025-08-20T12:00:00+0000 'Import util'
'''
