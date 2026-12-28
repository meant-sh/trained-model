"""Build cases/para/<slug>.jsonl from <slug>.txt and check each paraphrase.

Each line of <slug>.txt is "<case id><TAB><paraphrase>". The markers <1>, <2>
and <3> stand for the first, second and third URL of the original request, so
a URL is copied by the script and never retyped.
"""
import json
import re
import sys
from pathlib import Path

REPO = Path("/Users/dpetersen/Development/meant-trained-model")
HERE = REPO / "generators" / "curlpara"

# A URL runs to the next space. Punctuation that ends a sentence or a clause
# is not part of it.
URL = re.compile(r"https?://\S+")
TRAILING = ",.?:;)"


def urls_in(text):
    """Return the URLs of a request in order, without trailing punctuation."""
    return [match.rstrip(TRAILING) for match in URL.findall(text)]


def literal_tokens(text):
    """Return the words of a request that must be copied exactly.

    A word counts when it has a digit, an inner capital, or a character that
    marks a name, path, field or header (such as . / = _ @ { : # % + ~).
    """
    tokens = []
    for word in text.split():
        core = word.strip(",.?!;()")
        if core.endswith(":") and "://" not in core and not re.search(r"[-A-Z]", core):
            core = core.rstrip(":")
        if not core:
            continue
        marked = re.search(r"[0-9./=_@{}\[\]:#%+~&\"]", core)
        inner_capital = re.search(r"[A-Z]", core[1:]) or re.fullmatch(r"[A-Z]{2,}", core)
        dashed = "-" in core.strip("-")
        if marked or inner_capital or dashed:
            tokens.append(core)
    return tokens


def build(slug):
    """Write the paraphrase file for one slug and return the problems found."""
    source = {}
    with open(REPO / "cases" / "train" / f"{slug}.jsonl") as handle:
        for line in handle:
            if line.strip():
                case = json.loads(line)
                source[case["id"]] = case

    problems = []
    counts = {}
    rows = []
    for line in (HERE / f"{slug}.txt").read_text().splitlines():
        if not line.strip():
            continue
        case_id, text = line.split("\t", 1)
        if case_id not in source:
            problems.append(f"{case_id}: not in the source file")
            continue
        original = source[case_id]["request"]
        urls = urls_in(original)
        for position, url in enumerate(urls, start=1):
            text = text.replace(f"<{position}>", url)
        if re.search(r"<[0-9]>", text):
            problems.append(f"{case_id}: marker left in: {text}")
        counts[case_id] = counts.get(case_id, 0) + 1
        para_id = f"{case_id}-p{counts[case_id]}"
        for url in urls:
            # The URL must stand alone: followed by a space, the end, or
            # punctuation that the original also allows after a URL.
            if not re.search(re.escape(url) + r"(?=$|\s|[,.?:;)])", text):
                problems.append(f"{para_id}: URL missing: {url}")
        for token in literal_tokens(original):
            if token.lower() in ("i'd", "it's", "don't", "what's", "i'll"):
                continue
            # Case is free to change in a word such as POST or JSON. A colon
            # after a URL is sentence punctuation, and the URL check covers it.
            if token.startswith("http") or token.lower() in text.lower():
                continue
            if token not in text:
                problems.append(f"{para_id}: token missing: {token!r}  <-  {original}")
        if text.strip().lower() == original.strip().lower():
            problems.append(f"{para_id}: same as the original")
        rows.append({"id": para_id, "of": case_id, "request": text})

    seen = set()
    for row in rows:
        key = (row["of"], row["request"])
        if key in seen:
            problems.append(f"{row['id']}: repeats the other paraphrase")
        seen.add(key)

    out = REPO / "cases" / "para" / f"{slug}.jsonl"
    with open(out, "w") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    fewer = [case_id for case_id in source if counts.get(case_id, 0) < 2]
    print(f"{slug}: {len(rows)} paraphrases, {len(fewer)} cases with fewer than two")
    return problems


for slug in sys.argv[1:]:
    for problem in build(slug):
        print("  " + problem)
