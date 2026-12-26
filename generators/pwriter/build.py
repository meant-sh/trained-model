"""Build the pwriter case file and the swapped copies used to test the checks."""

import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

for name in ("batch1", "batch2", "batch3", "batch4"):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")):
        importlib.import_module(name)

REWORDED = {
    7: "need folders for next term. Lectures, Assignments and Readings, all inside one called Spring2027",
    10: "chapter one draft.docx should be called 01-opening.docx",
    12: "can you put draft- in front of the name of every docx file in here",
    17: "word count of chapter-03.md",
    24: "abstract.txt - how many characters? limit is 1500",
    26: "wich of the notes in here mention photosynthesis",
    30: "I am searching a note with office hours in its name, it is somewhere under my Documents folder",
    40: "copy the thesis folder thing and stick todays date on the end of the name, like thesis-2026-12-25",
    46: "essay.docx as a plain text file please",
    52: "what did i change between draft-monday.txt and draft-friday.txt",
    57: "whats the newest file in this folder",
    59: "the last 3 files i worked on in drafts",
    62: "everything under my Documents folder that i changed today, list the files",
    63: "clear out my Downloads folder: delete the files that are more than 30 days old",
    69: "get rid of the .tmp files in this folder",
    77: "wich course folder in Fall2026 is taking the most space",
    79: "how much free space do i have left on the disk",
    90: "the folder Untitled Folder should be named Poetry Workshop instead",
    93: "lab report final.docx goes in the BIO101 folder, move it there",
    96: "Please find for me all pdf under my Documents folder which have thesis in the name",
    97: "i want a compressed backup of the poems folder, call it poems.tar.gz",
    98: "number of files in my Downloads folder?",
}
"""Final wording for requests that sounded too much like their neighbours."""

for number, request in REWORDED.items():
    lib.CASES[number - 1]["request"] = request

lib.write_all(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
