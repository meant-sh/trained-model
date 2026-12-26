"""Reworded requests, keyed by case number, so the voices differ more. The first words of the old request guard against a shifted number."""

REWORDED = {
    11: ("change every .txt", "all txt files here -> md"),
    13: ("make the .JPG", "the extension on the JPG files is in capitals, can it be lowercase? only the extension, the rest of each name stays"),
    14: ("the .tar.gz files", "tar.gz files shoud end in .tgz instead"),
    27: ("replace spaces with underscores in all", "spaces to underscores, all filenames in this folder"),
    29: ("turn the underscores", "i want the underscores in the mp3 names to be spaces"),
    35: ("the csv files use", "csv files have dashes in name, please change the dashes to underscore"),
    36: ("add the prefix draft_", "Could you add draft_ to the front of every .docx file here?"),
    37: ("remove IMG_", "remove IMG_ from the begining of the photo names"),
    47: ("put a two digit", "I need the .md files to have a two digit number and a dash in front, alphabetical order, first one starts with 01-"),
    54: ("prefix every .log", "every .log gets its last modified date in front as YYYYMMDD then a dash"),
    61: ("replace draft with final", "filenames here say draft, make them say final"),
    65: ("in the png names", "png names: screen should be page"),
    76: ("lowercase the folder names", "Folder names in here are a mix of caps. Make them all lowercase please, and leave the files inside and beside them alone."),
    77: ("rename the img folder", "website/static has a folder img, it should be called images"),
    84: ("rename config/env/prod", "config/env/prod/settings.yaml -> settings.prod.yaml (stays in the same folder)"),
    90: ("make a folder called pdfs", "can you put all the pdfs in this folder into a new folder named pdfs?"),
    99: ("rename folder 2024 reports", "folder '2024 reports' needs a new name: reports-2024"),
}
