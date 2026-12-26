"""Generate the theme 1 cases: a question prints, a request to act changes things."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from caselib import Book
import part1

book = Book("t1")
part1.add_all(book)
for name in ("part2", "part3"):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")):
        __import__(name).add_all(book)
book.write()
