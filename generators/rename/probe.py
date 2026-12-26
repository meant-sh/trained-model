"""Probes for macOS behaviour, run only through the validator."""
from lib import C, write, validate, GEN

CASES = [
    C("probe", "e", "dir case rename", ["Photos/a"], "mv Photos photos", {"Photos": "photos"}, "true", "true"),
    C("probe", "e", "dir case rename -n", ["Photos/a"], "mv -n Photos photos", {"Photos": "photos"}, "true", "true"),
    C("probe", "e", "file case rename -n", ["README.md"], "mv -n README.md readme.md", {"README.md": "readme.md"}, "true", "true"),
    C("probe", "e", "file case rename", ["README.md"], "mv README.md readme.md", {"README.md": "readme.md"}, "true", "true"),
    C("probe", "e", "od depth first", ["Assets/Images/Icons/Home.SVG", "Assets/Fonts/Inter.TTF"],
      'for f in Assets/**/*(od); do mv -- "$f" "${f:h}/${f:t:l}"; done',
      {"Assets/Images/Icons/Home.SVG": "Assets/images/icons/home.svg", "Assets/Fonts/Inter.TTF": "Assets/fonts/inter.ttf",
       "Assets/Images": "Assets/images", "Assets/Images/Icons": "Assets/images/icons", "Assets/Fonts": "Assets/fonts"}, "true", "true"),
    C("probe", "e", "mv -n skip status 0", ["a", "b"], "mv -n a b && mv a c", {"a": "c"}, "true", "true"),
    C("probe", "e", "[[ -e ]] is case-insensitive", ["README.md"], "[[ -e readme.md ]] && mv README.md x", {"README.md": "x"}, "true", "true"),
    C("probe", "e", "mv same name errors but loop continues", ["a", "B"], 'for f in *; do mv -- "$f" "${f:l}"; done', {"B": "b"}, "true", "true"),
    C("probe", "e", "mv -n dir into existing dir", ["a/x", "b/y"], "mv -n a b", {"a": "b/a"}, "true", "true"),
]
write(CASES, "probe", GEN + "/probe.jsonl", GEN + "/probe_w.jsonl", GEN + "/probe_a.jsonl")
import subprocess, sys
print(subprocess.run([sys.executable, "/path/to/job/tools/validate_cases.py", GEN + "/probe.jsonl", "--verbose"], capture_output=True, text=True).stdout)
