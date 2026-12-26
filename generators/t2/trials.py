"""Run the wrong and alternative answers of this folder's cases through the validator."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from caselib import run_trials

run_trials(os.path.dirname(os.path.abspath(__file__)))
