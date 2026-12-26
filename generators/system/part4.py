"""Environment variables, PATH and installed programs."""
from common import C

C("environment", "print my PATH with one directory per line",
  ":",
  "echo $PATH | tr ':' '\\n'",
  r'''diff <(print -l ${(s.:.)PATH}) @O > /dev/null''',
  "reports", "echo $PATH", "print -l $path")

C("environment", "where is rsync installed",
  "mkdir -p bin && printf '#!/bin/sh\\necho fake\\n' > bin/rsync && chmod +x bin/rsync",
  "which rsync",
  r'''grep -q '^/usr/bin/rsync$' @O || grep -q '[ =]/usr/bin/rsync$' @O''',
  "reports", "rsync --version", "command -v rsync")

C("environment", "Full path of the tar binary that runs when I type tar?",
  ":",
  "whence -p tar",
  r'''grep -qF -- "$(whence -p tar)" @O''',
  "reports", "type -w tar", "which tar")

C("environment", "do i have htop installed",
  ":",
  "which htop",
  r'''p=$(whence -p htop)
if [[ -n $p ]]; then grep -qF -- "$p" @O; exit; fi
grep -q '/htop' @O && exit 1
[[ $MEANT_STATUS != 0 ]] || grep -Eiq 'not found|not installed|(^|[^a-z])no([^a-z]|$)' @O''',
  "reports", "which top", 'command -v htop || echo "not installed"')

C("environment", "wich git version do i have",
  ":",
  "git --version",
  r'''grep -qF -- "$(git --version | awk '{print $3}')" @O''',
  "reports", "which git", "git version")

C("environment", "save the OpenSSH client version string into sshver.txt",
  "echo 'OpenSSH_7.0 (from the old server)' > sshver.old",
  "ssh -V 2> sshver.txt",
  r'''[[ -s sshver.txt ]] && grep -qF -- "$(ssh -V 2>&1)" sshver.txt && [[ "$(<sshver.old)" == 'OpenSSH_7.0 (from the old server)' ]]''',
  "changes", "ssh -V > sshver.txt", "ssh -V > sshver.txt 2>&1")

C("environment", "what folder am i in",
  "mkdir -p src docs",
  "pwd",
  r'''grep -qxF -- "$HOME/work" @O || grep -qxF -- "$(pwd -P)" @O''',
  "reports", "echo $HOME", "echo $PWD")

C("environment", "run ./show.sh with DEBUG=1 and PORT=8081 set only for that one run",
  r'''cat > show.sh <<'EOS'
#!/bin/zsh
print -r -- "DEBUG=${DEBUG-unset} PORT=${PORT-unset}" > "${0:A:h}/last-run.txt"
EOS
chmod +x show.sh
echo 'DEBUG=unset PORT=3000' > last-run.txt
printf 'PORT=9999\nDEBUG=0\n' > .env''',
  "DEBUG=1 PORT=8081 ./show.sh",
  r'''[[ "$(<last-run.txt)" == 'DEBUG=1 PORT=8081' && "$(<.env)" == $'PORT=9999\nDEBUG=0' ]]''',
  "changes", "export DEBUG=1; ./show.sh", "env DEBUG=1 PORT=8081 ./show.sh")

C("environment", "Please run ./printcfg.sh with a completely empty environment except APP_MODE=test.",
  r'''cat > printcfg.sh <<'EOS'
#!/bin/sh
/usr/bin/env | /usr/bin/sort > env.out
EOS
chmod +x printcfg.sh
echo 'APP_MODE=prod' > env.out''',
  "env -i APP_MODE=test ./printcfg.sh",
  r'''grep -qx 'APP_MODE=test' env.out && ! grep -q '^HOME=' env.out && ! grep -q '^PATH=' env.out''',
  "changes", "APP_MODE=test ./printcfg.sh", "env -i APP_MODE=test /bin/sh ./printcfg.sh")

C("environment", "list just the names of all environment variables, sorted, without their values",
  ":",
  "env | cut -d= -f1 | sort",
  r'''grep -qx HOME @O && grep -qx PATH @O && ! grep -q '=' @O && sort -c @O''',
  "reports", "env | sort", "printenv | awk -F= '{print $1}' | sort")

C("environment", "show the environment variables that have HOME in the name, with values",
  ":",
  "env | grep '^[^=]*HOME'",
  r'''grep -qxF -- "HOME=$HOME" @O && ! grep -q '^PATH=' @O''',
  "reports", "env", "printenv | grep HOME")

C("environment", "run greet with tools/bin from this folder put at the front of PATH, just for this command",
  r'''mkdir -p tools/bin old/bin
cat > tools/bin/greet <<'EOS'
#!/bin/zsh
print "greet: $(stamp)"
EOS
printf '#!/bin/zsh\nprint build-7741\n' > tools/bin/stamp
printf '#!/bin/zsh\nprint "greet: old copy"\n' > old/bin/greet
chmod +x tools/bin/greet tools/bin/stamp old/bin/greet''',
  'PATH="$PWD/tools/bin:$PATH" greet',
  r'''grep -qx 'greet: build-7741' @O''',
  "reports", "./tools/bin/greet", 'env PATH="$HOME/work/tools/bin:$PATH" greet')

C("environment", "is echo a shell builtin or a real program?",
  ":",
  "type echo",
  r'''grep -Eiq 'built-?in' @O''',
  "reports", "command -v echo", "whence -v echo")

C("environment", "how many directories are in my PATH",
  ":",
  "echo $PATH | tr ':' '\\n' | wc -l",
  r'''grep -qw -- "$#path" @O''',
  "reports", "echo $PATH | wc -c", "echo $#path")

C("environment", "what commands do I have whose name starts with zip",
  "touch zipfile-notes.txt",
  "ls /usr/bin /bin /usr/sbin /sbin | grep '^zip'",
  r'''[[ -s $MEANT_STDOUT ]] || exit 1
for d in $path; do for f in $d/zip*(N:t); do grep -qw -- "$f" @O || exit 1; done; done
! grep -q 'zipfile-notes' @O''',
  "reports", "which zip", "print -l ${^path}/zip*(N:t)")
