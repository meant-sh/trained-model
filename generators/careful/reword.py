"""One-off: vary the voice of some requests in the batch files."""
import glob

SWAPS = {
    '"delete the build folder"': '"get rid of the build folder"',
    '"delete report.pdf from this folder"': '"can you delete report.pdf from this folder?"',
    '"empty the tmp folder but keep the folder itself"': '"empty out tmp, folder stays"',
    '"delete the empty files in data"': '"data has some zero byte files in it, delete those"',
    '"push main to the backup remote"': '"push main to the backup remote not origin"',
    '"undo my last commit but keep the changes"': '"undo last commit, keep teh changes"',
    '"apply my latest stash but keep it in the stash list"': '"Could you please apply my latest stash, but keep it in the stash list?"',
    '"sort the lines of words.txt in place"': '"words.txt sort lines in place"',
    '"unstage everything, I don\'t want to lose any edits"': '"please unstage all the files, I do not want to lose any edit of them"',
    '"copy the folder photos into backup so it ends up as backup/photos"': '"how do i copy the folder photos into backup so it ends up as backup/photos"',
    '"remove the symlink current but leave the folder it points to alone"': '"current is a symlink, remove just the link, the folder it points at must stay"',
    '"delete all of my stashes"': '"drop all my stashes, every one"',
    '"make a jpeg version of logo.png, keep the png"': '"need a jpeg version of logo.png, keep the png"',
    '"trim big.log down to its first 100 lines"': '"big.log is huge, cut it down to only its first 100 lines"',
    '"abort the merge that\'s in progress"': '"the merge went sideways, abort it"',
    '"delete the blank lines in draft.md, edit the file itself"': '"draft.md: drop the blank lines, change the file itself"',
    '"remove all the empty folders under project"': '"Are there empty folders under project? Remove all of them."',
    '"unzip pics.zip without overwriting anything that\'s already here"': '"unzip pics.zip but dont overwrite anything thats already here"',
}
done = set()
for path in sorted(glob.glob("b[1-4].py")):
    text = open(path).read()
    for old, new in SWAPS.items():
        if old in text:
            text = text.replace(old, new)
            done.add(old)
    open(path, "w").write(text)
print("not found:", [k for k in SWAPS if k not in done])
