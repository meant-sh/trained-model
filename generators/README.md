# Scripts the case writers used

Each folder holds the scripts one case-writing agent wrote to produce its file. Most folders are named after the file in `cases/train/` they produced. `dev-a` and `dev-b` produced the two halves of the development set, and `repair-v5` made the repairs listed in [briefs/REPAIR-v5.md](../briefs/REPAIR-v5.md).

Read them to see how a file of cases was written and how its writer tried wrong and alternative answers. They are kept as the writers left them and are not maintained. The case files in `cases/` and `dev/` are the source of the training and development data, not these scripts.

Only scripts and small settings files are here. The trial output the writers kept next to them is left out.

Some scripts hold the path of the folder the job ran in. It was replaced with `/path/to/job`, and the writers' scratch folder with `/tmp/scratch`. To run such a script, change that path to your checkout and compare the folder names with the table in [briefs/README.md](../briefs/README.md). A script runs the setups and commands its writer wrote, so read it first and run it only where [tools/validate_cases.py](../tools/validate_cases.py) would: in a throwaway folder.
