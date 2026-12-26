"""Shared helpers for the dev-b case generator."""

PRE_SETUP = r'''snap() { shasum -a 256 -- "$@" > "$HOME/.snap" }
'''
PRE_CHECK = r'''ok() { shasum -a 256 -c --status "$HOME/.snap" 2>/dev/null }
out=$MEANT_STDOUT
'''
GIT = r'''git init -q -b main .
git config user.name 'Sam Tester'; git config user.email sam@example.com
ci() { GIT_AUTHOR_DATE="2026-03-$1T10:00:00+0000" GIT_COMMITTER_DATE="2026-03-$1T10:00:00+0000" git commit -q -m "$2" "${@:3}" }
'''
PNG = r'''seed() { print -n 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==' | base64 -d > "$HOME/.seed.png" }
seed
'''

CASES = []


def case(cat, level, kind, request, setup, reference, check, wrong=None, alt=None):
    """Add one case. wrong and alt are optional probe commands for the check."""
    CASES.append(dict(cat=cat, level=level, kind=kind, request=request,
                      setup=PRE_SETUP + setup.strip() + "\n", reference=reference.strip(),
                      check=PRE_CHECK + check.strip() + "\n", wrong=wrong, alt=alt))
