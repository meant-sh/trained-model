PRE = r'''git init -q -b main
ci() { GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git commit -q -m "$2"; }
cia() { GIT_AUTHOR_NAME="$1" GIT_AUTHOR_EMAIL="$2" GIT_COMMITTER_NAME="$1" GIT_COMMITTER_EMAIL="$2" GIT_AUTHOR_DATE="$3" GIT_COMMITTER_DATE="$3" git commit -q -m "$4"; }
'''
# check helpers: has SUBJECT -> stdout names that commit by subject or short hash
HAS = r'''has() { grep -qF -- "$1" "$MEANT_STDOUT" && return 0; local h=$(git log --all -1 --format=%h -F --grep="$1"); [[ -n $h ]] && grep -qF -- "$h" "$MEANT_STDOUT"; }
out() { grep -qF -- "$1" "$MEANT_STDOUT"; }
'''
def remote(name, push='main'):
    s = f'git init -q --bare -b main $HOME/remotes/{name}.git\ngit remote add {name} $HOME/remotes/{name}.git\n'
    if push: s += f'git push -q {name} {push}\n'
    return s
def case(cat, kind, request, setup, reference, check):
    return dict(category=cat, kind=kind, request=request, setup=setup.strip()+'\n', reference=reference, check=check.strip()+'\n')
