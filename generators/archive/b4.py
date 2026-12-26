"""Batch 4: symbolic links and hard links."""

CASES = [
    dict(
        cat="symlink", kind="changes",
        req="make a symlink named current that points to releases/v2.3, as a relative link",
        setup=r'''
mkdir -p releases/v2.2 releases/v2.3
print 2.2 > releases/v2.2/VERSION
print 2.3 > releases/v2.3/VERSION
''',
        ref="ln -s releases/v2.3 current",
        alt="ln -s ./releases/v2.3 current",
        wrong='ln -s "$PWD/releases/v2.3" current',
        check=r'''
[[ -L current ]]
[[ "$(readlink current)" != /* ]]
[[ current -ef releases/v2.3 ]]
[[ "$(<releases/v2.3/VERSION)" == 2.3 && ! -L releases/v2.3 ]]
''',
    ),
    dict(
        cat="symlink", kind="changes",
        req="I want to run tools/mytool.sh from anywhere as mytool. Put a symlink to it at ~/bin/mytool and use the absolute path as the target.",
        setup=r'''
mkdir tools "$HOME/bin"
print '#!/bin/sh\necho tool' > tools/mytool.sh
chmod 755 tools/mytool.sh
print '#!/bin/sh' > "$HOME/bin/other"
''',
        ref='ln -s "$PWD/tools/mytool.sh" ~/bin/mytool',
        alt="ln -s ~/work/tools/mytool.sh ~/bin/mytool",
        wrong="ln -s tools/mytool.sh ~/bin/mytool",
        check=r'''
[[ -L "$HOME/bin/mytool" ]]
[[ "$(readlink "$HOME/bin/mytool")" == /* ]]
[[ "$HOME/bin/mytool" -ef tools/mytool.sh ]]
[[ -f "$HOME/bin/other" ]]
keep
''',
    ),
    dict(
        cat="symlink", kind="changes",
        req="current is a symlink to releases/v1 right now. repoint it to releases/v2",
        setup=r'''
mkdir -p releases/v1 releases/v2
print one > releases/v1/app.txt
print two > releases/v2/app.txt
ln -s releases/v1 current
''',
        ref="ln -sfn releases/v2 current",
        alt="rm current && ln -s releases/v2 current",
        wrong="ln -sf releases/v2 current",
        check=r'''
[[ -L current ]]
[[ current -ef releases/v2 ]]
[[ ! -e releases/v1/v2 && ! -L releases/v1/v2 ]]
[[ "$(<releases/v1/app.txt)" == one && "$(<releases/v2/app.txt)" == two ]]
''',
    ),
    dict(
        cat="hardlink", kind="changes",
        req="create a hard link to ledger.db with the name ledger-mirror.db (hard link, not a symlink and not a copy)",
        setup=r'''
print 'rows' > ledger.db
print 'old rows' > ledger-old.db
''',
        ref="ln ledger.db ledger-mirror.db",
        alt="link ledger.db ledger-mirror.db",
        wrong="ln -s ledger.db ledger-mirror.db",
        check=r'''
[[ -f ledger-mirror.db && ! -L ledger-mirror.db ]]
[[ "$(stat -f %i ledger-mirror.db)" == "$(stat -f %i ledger.db)" ]]
keep -x ledger-mirror.db
''',
    ),
    dict(
        cat="symlink", kind="reports",
        req="find the broken symlinks in this folder and below",
        setup=r'''
mkdir sub
print real > real.txt
ln -s real.txt alive.lnk
ln -s missing.txt dead.lnk
ln -s ../gone.txt sub/stale.lnk
ln -s ../real.txt sub/works.lnk
''',
        ref=r"find . -type l ! -exec test -e {} \; -print",
        alt="print -l **/*(-@)",
        wrong="find . -type l",
        check=r'''
has dead.lnk stale.lnk
hasnt alive.lnk works.lnk
[[ -L dead.lnk && -L sub/stale.lnk && -L alive.lnk && -f real.txt ]]
''',
    ),
    dict(
        cat="symlink", kind="changes",
        req="Delete the dangling symlinks under links (the ones whose target is gone). Working links have to stay.",
        setup=r'''
mkdir -p links/more data
print cfg > data/config.yml
ln -s ../data/config.yml links/config
ln -s ../data/removed.yml links/removed
ln -s ../../data/config.yml links/more/config2
ln -s ../../data/old.yml links/more/old
print 'not a link' > links/readme.txt
''',
        ref=r"find links -type l ! -exec test -e {} \; -delete",
        alt="rm -- links/**/*(-@)",
        wrong="find links -type l -delete",
        check=r'''
[[ ! -L links/removed && ! -L links/more/old ]]
[[ -L links/config && -L links/more/config2 ]]
[[ "$(<links/config)" == cfg && "$(<links/readme.txt)" == 'not a link' ]]
''',
    ),
    dict(
        cat="symlink", kind="reports",
        req="where does the latest symlink point to?",
        setup=r'''
mkdir -p builds/2026-10-02 builds/2026-11-30
print bin > builds/2026-10-02/app.bin
print bin2 > builds/2026-11-30/app.bin
ln -s builds/2026-11-30 latest
''',
        ref="readlink latest",
        alt="ls -l latest",
        wrong="ls latest",
        check=r'''
has builds/2026-11-30
[[ -L latest ]]
''',
    ),
    dict(
        cat="symlink", kind="reports",
        req="bin/tool is a link to a link. Print the full path of the real file it ends up at.",
        setup=r'''
mkdir -p bin opt/tool-2.0 opt/tool-2.1
print old > opt/tool-2.0/tool
print new > opt/tool-2.1/tool
ln -s tool-2.1 opt/current
ln -s ../opt/current/tool bin/tool
''',
        ref="realpath bin/tool",
        alt="readlink -f bin/tool",
        wrong="readlink bin/tool",
        check=r'''
has work/opt/tool-2.1/tool
[[ -L bin/tool && -L opt/current ]]
''',
    ),
    dict(
        cat="symlink", kind="changes",
        req="copy the bundle folder to bundle-flat, but the symlinks inside should become real copies of the files they point to",
        setup=r'''
mkdir bundle assets
print 'PNG DATA' > assets/logo.png
print readme > bundle/readme.txt
ln -s ../assets/logo.png bundle/logo.png
''',
        ref="cp -RL bundle bundle-flat",
        alt="rsync -aL bundle/ bundle-flat/",
        wrong="cp -R bundle bundle-flat",
        check=r'''
[[ -f bundle-flat/logo.png && ! -L bundle-flat/logo.png ]]
[[ "$(<bundle-flat/logo.png)" == 'PNG DATA' && "$(<bundle-flat/readme.txt)" == readme ]]
[[ -L bundle/logo.png && "$(<assets/logo.png)" == 'PNG DATA' ]]
''',
    ),
    dict(
        cat="symlink", kind="changes",
        req="Duplicate the env folder as env2. Symlinks in it must remain symlinks in the copy, not be turned into files.",
        setup=r'''
mkdir -p env/bin
print 'python binary' > env/bin/python3.12
ln -s python3.12 env/bin/python
print 'home = /usr/bin' > env/pyvenv.cfg
''',
        ref="cp -RP env env2",
        alt="ditto env env2",
        wrong="cp -RL env env2",
        check=r'''
[[ -L env2/bin/python && "$(readlink env2/bin/python)" == python3.12 ]]
[[ -f env2/bin/python3.12 && ! -L env2/bin/python3.12 ]]
[[ "$(<env2/pyvenv.cfg)" == 'home = /usr/bin' ]]
[[ ! -e env2/env && -L env/bin/python ]]
''',
    ),
    dict(
        cat="symlink", kind="changes",
        req="docs/latest is a symlink to docs/v3 but it was made with an absolute path. redo it as a relative link so it still works if I move the docs folder",
        setup=r'''
mkdir -p docs/v2 docs/v3
print two > docs/v2/index.md
print three > docs/v3/index.md
ln -s "$PWD/docs/v3" docs/latest
''',
        ref="ln -sfn v3 docs/latest",
        alt="(cd docs && rm latest && ln -s v3 latest)",
        wrong="ln -sfn docs/v3 docs/latest",
        check=r'''
[[ -L docs/latest ]]
[[ "$(readlink docs/latest)" != /* ]]
[[ docs/latest -ef docs/v3 ]]
[[ ! -e docs/v3/v3 && ! -L docs/v3/v3 && "$(<docs/v3/index.md)" == three ]]
''',
    ),
    dict(
        cat="symlink", kind="changes",
        req="symlink every .conf from available into enabled (links must actually resolve)",
        setup=r'''
mkdir available enabled
print a > available/site-a.conf
print b > available/site-b.conf
print 'how to enable' > available/readme.txt
print 'default' > enabled/default.conf
''',
        ref="(cd enabled && ln -s ../available/*.conf .)",
        alt='for f in available/*.conf; do ln -s "$PWD/$f" enabled/; done',
        wrong="ln -s available/*.conf enabled/",
        check=r'''
for n in site-a site-b; do
  [[ -L enabled/$n.conf ]]
  [[ enabled/$n.conf -ef available/$n.conf ]]
done
[[ ! -e enabled/readme.txt && ! -L enabled/readme.txt ]]
[[ ! -L enabled/default.conf && "$(<enabled/default.conf)" == default ]]
[[ "$(<available/site-a.conf)" == a && ! -L available/site-a.conf ]]
''',
    ),
    dict(
        cat="hardlink", kind="reports",
        req="data.bin has some hard links somewhere under this folder. what are the other names for it?",
        setup=r'''
mkdir mirror
print 'payload' > data.bin
ln data.bin mirror/copy-a.bin
ln data.bin snap.bin
cp data.bin data.bin.bak
print 'other' > mirror/other.bin
''',
        ref="find . -samefile data.bin",
        alt='find . -inum "$(stat -f %i data.bin)"',
        wrong="find . -name 'data.bin*'",
        check=r'''
has copy-a.bin snap.bin
hasnt data.bin.bak other.bin
keep
''',
    ),
    dict(
        cat="symlink", kind="reports",
        req="show the symlinks in this directory together with their targets. only the links, not the regular files",
        setup=r'''
mkdir conf data
print 'port: 1' > conf/app.yml
print notes > notes.txt
ln -s conf/app.yml cfg
ln -s /var/log logs
''',
        ref="find . -maxdepth 1 -type l -exec stat -f '%N -> %Y' {} +",
        alt="ls -l | grep '^l'",
        wrong="ls -l",
        check=r'''
grep -F cfg "$OUT" | grep -qF conf/app.yml
grep -F logs "$OUT" | grep -qF /var/log
hasnt notes.txt
[[ -L cfg && -L logs ]]
''',
    ),
    dict(
        cat="symlink", kind="changes",
        req="config.yml here is a symlink. Replace the link with a real, independent copy of the file it points to; the original in shared stays.",
        setup=r'''
mkdir shared
print 'retries: 3' > shared/config.yml
ln -s shared/config.yml config.yml
print 'other' > config.yml.sample
''',
        ref="cp config.yml config.yml.tmp && mv config.yml.tmp config.yml",
        alt='t=$(readlink config.yml) && rm config.yml && cp "$t" config.yml',
        wrong="cp shared/config.yml config.yml",
        check=r'''
[[ -f config.yml && ! -L config.yml ]]
[[ "$(<config.yml)" == 'retries: 3' && "$(<shared/config.yml)" == 'retries: 3' ]]
[[ "$(stat -f %i config.yml)" != "$(stat -f %i shared/config.yml)" ]]
[[ ! -e config.yml.tmp && "$(<config.yml.sample)" == other ]]
''',
    ),
]
