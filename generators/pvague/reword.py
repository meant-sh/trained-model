"""One-off: roughen some request wordings in the batch files."""
import glob
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SWAPS = {
    '"count the lines in access.log"': '"how many lines does access.log have, real quick"',
    '"find the empty folders under project"': '"wich folders under project are empty"',
    '"make deploy.sh executable"': '"deploy.sh wont run, says permission denied. make it executable"',
    '"zip up the report folder into report.zip"': '"zip up teh report folder into report.zip"',
    '"what branch am i on"': '"wait what branch am i on rn"',
    '"convert logo.png to a jpg"': '"i am needing logo.png as jpg also, please to convert"',
    '"let everybody read welcome.txt"': '"everbody should be able to read welcome.txt, right now only i can"',
    '"make a tar.gz of the src folder named src-2024-06-01.tar.gz"': '"Could you please create a gzipped tarball of the src folder for me, named src-2024-06-01.tar.gz? Thank you!"',
    '"what macos version is this"': '"which macos verison is this machine on"',
    '"replace every localhost with 127.0.0.1 in hosts.conf"': '"in hosts.conf all the localhost must become 127.0.0.1, every one of them"',
    '"tag the commit before the last one as v1.4.0"': '"need a tag v1.4.0 but on the commit before the last one, not the newest"',
    '"remove the empty folder old-stuff"': '"old-stuff is an empty dir, remove it pls"',
    '"how many words in thesis.docx"': '"word count of thesis.docx??"',
    '"sum up the amount column in sales.csv"': '"whats the total if you add up the amount column in sales.csv"',
    '"what are the 3 biggest files in downloads"': '"top 3 bigest files in downloads"',
    '"make a new branch called feature-search and switch to it"': '"new branch feature-search and switch to it"',
    '"rotate scan-04.jpg 90 degrees clockwise"': '"scan-04.jpg is sideways, rotate it 90 degres clockwise"',
    '"find the lines with ERROR in app.log"': '"I would like to see only the lines of app.log that contain ERROR, please."',
    '"how many cpu cores does this machine have"': '"how many cpu cores has this machine"',
    '"delete all the .tmp files in here"': '"delete all the .tmp files in here, just this dir"',
}
done = 0
for path in glob.glob(os.path.join(HERE, "b?.py")):
    text = open(path).read()
    for old, new in SWAPS.items():
        if old in text:
            text = text.replace(old, new)
            done += 1
    open(path, "w").write(text)
print(done, "of", len(SWAPS))
