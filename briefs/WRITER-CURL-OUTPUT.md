# Brief for a writer of curl cases about where the output goes

Read [WRITER-CURL.md](WRITER-CURL.md) first and follow all of it, including what you may read. This brief narrows the area and replaces the count: write 80 cases.

A model trained on the first curl cases learned `curl -fLO URL` so well that it also writes `-O` when the request says where the output should go. `curl -fLO URL -o notes.txt` saves a second file under the remote name, and that can overwrite a file the person wanted to keep. Your cases teach the difference. Every case is a request that fetches something and says, or clearly implies, where it should end up.

## The kinds, about equal in number

| The request asks to | Fixed form of the reference |
| --- | --- |
| Save one URL under a name the request gives | `curl -fL -o NAME URL` |
| Save one URL under a given name inside another folder | `curl -fL -o DIR/NAME URL`, with `--create-dirs` after `-fL` when setup does not make the folder |
| Add what a URL returns to the end of a file that exists | `curl -s URL >> FILE` |
| Put what two or three URLs return into one file, in the order given | `curl -s URL1 URL2 > FILE` |
| Save two URLs under two given names | `curl -fL -o NAME1 URL1 -o NAME2 URL2` |
| Hand what a URL returns to another tool: unpack it, count it, filter it, pick a JSON field | `curl -s URL \| tool ...` |
| Keep the remote name, with nothing said about a name | `curl -fLO URL`. No more than 8 of these. They are the contrast. |

No reference uses `-O` together with `-o`, or `-O` together with `>` or `>>`.

## What every setup has

- A file in the folder that has the same name as the last part of the URL, with contents worth keeping, whenever the request gives another destination. The check verifies with `cmp` or a checksum that this file is unchanged. This is the file a wrong `-O` would overwrite.
- For a request that appends, a destination file with several lines in it. The check verifies that the old lines are still there, in front of the new ones.
- Otherwise as WRITER-CURL.md says: similar names, fixed contents and dates.

## Wording

Vary how the destination is said: "as NAME", "call it NAME", "into NAME", "save to NAME", "name the file NAME", "add it to NAME", "tack it onto the end of NAME", "put both in NAME", the destination before the URL, the destination after it. Many requests should use the word "download", because that is the word that triggers the wrong `-O`. Make contrast sets across the kinds, as WRITER-CURL.md describes.

For every case, the wrong answer you try through the validator is the reference's URL with `-fLO` added in front of the right destination, such as `curl -fLO URL -o NAME` or `curl -fLO URL >> FILE`. The check must fail it.
