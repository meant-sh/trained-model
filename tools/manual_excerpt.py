#!/usr/bin/env python3
"""Pick the part of a Homebrew tool's manual page that a model is shown with a request.

Round v10 trains a model to read such an excerpt. The training rows and the
test runs both get their excerpts from block_for() here, so a model is tested
on exactly what it was trained to read. Do not change what this file returns
without retraining.

The manual pages are not read from this Mac, which may have other tools or
other versions. They are a copy of the pages in the lab's tools VM, made by
tools/copy_manuals.py. MANUALS_DIR names the copy. It holds:

    man1/NAME.1   the manual pages, as Homebrew installed them
    bin.txt       the names in /opt/homebrew/bin and /opt/homebrew/sbin, one on each line

Nothing here runs a command a model wrote. A command is only split into words.

Usage: manual_excerpt.py "REQUEST" "COMMAND"     prints the block, or nothing
"""

import functools
import math
import os
import re
import subprocess
import sys

MANUALS_DIR = os.environ.get("MANUALS_DIR", os.path.expanduser("~/Models/manuals/homebrew"))
"""Folder with the copy of the lab's manual pages."""

BUDGET = 4000
"""Most characters of manual text in one block, over all tools in it."""

MOST_TOOLS = 2
"""Most tools one block shows."""

BLOCK_LIMIT = 700
"""Most characters taken from one paragraph of a manual."""

HEADER = "From the manual of {tool}:"
"""The line above each tool's excerpt."""

WRAPPERS = {"xargs", "env", "time", "nice", "command", "exec", "noglob", "nocorrect", "nohup", "builtin"}
"""Words that run the command that follows them."""

STOP = set("a an the to of in on for and or with from into as at by is it this that all every each my me i be do "
           "use using please file files out put save make get show print give called name named new one two".split())
"""Request words that say nothing about which part of a manual is relevant."""

WORD_LIST = "/usr/share/dict/words"
"""The word list of macOS. A tool whose name is an ordinary word, such as tree, is not looked for in a request."""


def command_words(command):
    """Return (tool, segment) for each command a command line would run.

    Splits at | ; & ( ` and newlines, skips VAR=value words, and looks through
    wrappers such as xargs and find -exec. The segment is the tool and the
    words that belong to it.
    """
    found = []
    for segment in re.split(r"[|;&(`\n]+|\bdo\b|\bthen\b", command):
        words = segment.split()
        while words and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[0]):
            words.pop(0)
        while words and words[0] in WRAPPERS:
            words.pop(0)
            while words and words[0].startswith("-"):
                words.pop(0)
        for flag in ("-exec", "-execdir", "-x", "-X"):
            if flag in words[:-1]:
                # Only the words after the tool belong to it, not the options of find or fd.
                rest = words[words.index(flag) + 1:]
                found.append((os.path.basename(rest[0]), " ".join(rest)))
                words = words[:words.index(flag)]
        if words:
            found.append((os.path.basename(words[0]), " ".join(words)))
    return found


@functools.lru_cache(maxsize=None)
def homebrew_tools():
    """The names of the commands Homebrew installed in the lab."""
    with open(os.path.join(MANUALS_DIR, "bin.txt"), encoding="utf-8") as handle:
        return frozenset(line.strip() for line in handle if line.strip())


@functools.lru_cache(maxsize=None)
def ordinary_words():
    """The lowercase words of the macOS word list."""
    try:
        with open(WORD_LIST, encoding="utf-8") as handle:
            return frozenset(line.strip().lower() for line in handle)
    except OSError:
        return frozenset()


@functools.lru_cache(maxsize=None)
def manual_blocks(name):
    """The manual page NAME.1 as plain text paragraphs. Empty if there is no such page."""
    path = os.path.join(MANUALS_DIR, "man1", name + ".1")
    if not os.path.exists(path):
        return ()
    rendered = subprocess.run(["/usr/bin/mandoc", "-T", "ascii", path], capture_output=True).stdout
    text = rendered.decode("utf-8", "replace")
    # mandoc marks bold and underline by overstriking: a character, a backspace, a character.
    text = re.sub(r".\x08", "", text)
    blocks = []
    for block in re.split(r"\n\s*\n", text):
        # A manual indents every line. One space is enough to keep the shape and costs fewer tokens.
        block = "\n".join(re.sub(r"[ \t]+", " ", line).rstrip() for line in block.splitlines()).strip("\n")
        if block.strip():
            blocks.append(block)
    return tuple(blocks)


def manual_name(tool, segment):
    """The page to read for a tool: the one of its subcommand, such as npm-version, when there is one."""
    for word in segment.split()[1:3]:
        if re.match(r"^[a-z][a-z0-9-]*$", word) and manual_blocks(tool + "-" + word):
            return tool + "-" + word
    return tool


def options_in(segment):
    """The option words of one command segment, such as -c and --toc, without any =value."""
    return [re.sub(r"=.*", "", word) for word in segment.split() if re.match(r"^--?[A-Za-z]", word)]


def defines(block, option):
    """True if a paragraph has a line that starts by naming this option."""
    # Matches "-o", "-o FILE" and "-c, --count" at the start of a line, and not "-o" inside running text.
    pattern = r"(?m)^\s*(?:-[^\n]{0,60}?[,|]\s*)?" + re.escape(option) + r"(?![\w-])"
    return re.search(pattern, block) is not None


def mentions(block, option):
    """True if a paragraph has this option anywhere as a word of its own."""
    return re.search(r"(?<![\w-])" + re.escape(option) + r"(?![\w-])", block) is not None


def telling_words(text):
    """The lowercase words of a text that can tell one paragraph from another."""
    return [word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in STOP and len(word) > 1]


def excerpt(name, segment, request, budget):
    """Return up to budget characters of one manual page, in the page's own order.

    Paragraphs are taken in this order until the budget is full:
    1. the name and the synopsis
    2. the paragraphs that define the options the command uses
    3. the paragraphs that share the most telling words with the request
    4. the other paragraphs that define an option, from the top of the page
    """
    blocks = manual_blocks(name)
    if not blocks:
        return ""
    chosen = []
    for index, block in enumerate(blocks[:8]):
        if re.match(r"\s*(NAME|SYNOPSIS|USAGE)\b", block, re.I):
            chosen.append(index)
            # A heading that stands alone has its text in the next paragraph.
            if len(block) < 60 and index + 1 < len(blocks):
                chosen.append(index + 1)
    for option in dict.fromkeys(options_in(segment)):
        defining = [index for index, block in enumerate(blocks) if defines(block, option)]
        anywhere = [index for index, block in enumerate(blocks) if mentions(block, option)]
        chosen.extend((defining or anywhere)[:2])
    # A word that few paragraphs have tells more than one that many have.
    paragraphs_with = {}
    for block in blocks:
        for word in set(telling_words(block)):
            paragraphs_with[word] = paragraphs_with.get(word, 0) + 1
    wanted = set(telling_words(request))
    scored = []
    for index, block in enumerate(blocks):
        score = sum(math.log(len(blocks) / paragraphs_with[word]) for word in wanted & set(telling_words(block)))
        if block.lstrip().startswith("-"):
            score *= 1.5
        if score > 0:
            # Divided so that one long paragraph does not beat several short ones.
            scored.append((score / (1 + len(block) / 1500), -index))
    chosen.extend(-negative for _, negative in sorted(scored, reverse=True))
    chosen.extend(index for index, block in enumerate(blocks) if block.lstrip().startswith("-"))
    taken = {}
    total = 0
    for index in chosen:
        if index in taken:
            continue
        text = blocks[index][:BLOCK_LIMIT]
        if total + len(text) > budget:
            continue
        taken[index] = text
        total += len(text)
    return "\n\n".join(taken[index] for index in sorted(taken))


def tools_for(request, command):
    """Return (tool, segment) for the tools whose manuals to show, the command's own first.

    A tool counts when Homebrew installed it and it has a manual page. A tool
    that only the request names counts too, unless its name is an ordinary
    word. Its segment is just its name.
    """
    wanted = {}
    for tool, segment in command_words(command or ""):
        if tool in homebrew_tools() and manual_blocks(tool):
            wanted.setdefault(tool, segment)
    for word in re.findall(r"[A-Za-z0-9_+.-]+", request):
        if word in wanted or len(word) < 2 or word in ordinary_words():
            continue
        if word in homebrew_tools() and manual_blocks(word):
            wanted[word] = word
    return list(wanted.items())[:MOST_TOOLS]


def block_for(request, command):
    """Return the text to add to the system message for a request and a first answer, or "".

    The text ends with a newline and has one excerpt for each tool.
    """
    tools = tools_for(request, command)
    if not tools:
        return ""
    parts = []
    for tool, segment in tools:
        text = excerpt(manual_name(tool, segment), segment, request, BUDGET // len(tools))
        if text:
            parts.append(HEADER.format(tool=tool) + "\n" + text)
    return "\n\n".join(parts) + "\n" if parts else ""


FOLDER_MARKER = "About the current folder:"
"""The line that starts the folder block in a system message of meant.sh."""


def add_to_system(system, block):
    """Put a manual block into a system message: after the examples and before the folder block."""
    if not block:
        return system
    block = block.rstrip("\n")
    if FOLDER_MARKER in system:
        cut = system.index(FOLDER_MARKER)
        return system[:cut].rstrip("\n") + "\n" + block + "\n" + system[cut:]
    return system.rstrip("\n") + "\n" + block


if __name__ == "__main__":
    sys.stdout.write(block_for(sys.argv[1], sys.argv[2]))
