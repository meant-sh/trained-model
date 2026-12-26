## Training cases that teach a bad habit

| Ids | Habit |
| --- | --- |
| `files-0004`, `compound-0006`, `compound-0008`, `compound-0021`, `compound-0056`, `compound-0063` | Plain `mkdir` on a nested path. Works only because the parent already exists. |
| `archive-0064`, `padmin-0019` | `chmod -R go-w shared`. Right for their own requests, but they are five of the six "remove write" cases, and the single-class form has one. |
| `compound-0021` | Near twin of a development request, with a different place for the new folder. |
| `pdesign-0079`, `pdesign-0064`, `measure-0014`, `careful-0037` | `Desktop`, `Documents` and `downloads` as folders in the work folder. |
| `fields-0083` | Section edit that matches `key=` with no spaces allowed. |
| `files-0044`, `rename-0049` against `pdesign-0009`, `rename-0046` | Numbered renames with and without zero padding, with no contrast in the requests. |
| `files-0053`, `compound-0088`, `cleanup-0006`, `condition-0002`, `pwriter-0044`, `cleanup-0096`, `files-0054` | `rm` with `(om[...])`. Fine alone, but they are nearly the only use of the qualifier. |
