"""Generate the theme 2 cases: build a new name from part of the old one."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from caselib import Book
import part1

book = Book("t2")
part1.add_all(book)
if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2.py")):
    __import__("part2").add_all(book)
book.write()
