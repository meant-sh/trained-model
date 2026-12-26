import json
J='/path/to/job/cases/train/report.jsonl'
cases={json.loads(l)['id']:json.loads(l) for l in open(J)}
ALT={
1:[("find . -name '*.pdf'",0),("ls -R | grep '\\.pdf$'",0),("find . -type f -iname '*.pdf'",1)],
3:[("ls -lS ~/Downloads | head -5",1),("find ~/Downloads -type f -exec ls -lS {} + | head -1",1)],
5:[("du -sk photos",1),("du -s photos",1),("du -sh photos-old",0)],
6:[("ls -a",0),("ls -A | grep '^\\.'",1),("find . -maxdepth 1 -name '.*'",1)],
14:[("stat -f '%Sp' deploy.sh",1),("stat -f '%Lp' deploy.sh",1)],
20:[("find . -type f -newermt 2022-12-31 ! -newermt 2023-12-31",0)],
21:[("du -a src | sort -rn | head -3",0),("ls -lS src/**/*(.) | head -3",1)],
27:[("ls -t **/*(.) | head -5",1)],
28:[("find ~/Movies -size +10M",1)],
29:[("find configs -type f -size -1k",0)],
30:[("cat **/*.log(.) | wc -c",1)],
37:[("du -a dist/* | sort -rn",1),("ls -l dist",0)],
40:[("find photos -iname '*.jp*g' | wc -l",0)],
46:[("du -sh node_modules/* | sort -rh | head -1",1),("du -sh node_modules/*",0)],
47:[("du -sk */ | sort -rn",1),("du -sh */",0)],
54:[("find . -type d | wc -l",0)],
59:[("du -h ~/Downloads/*",1),("ls -l ~/Downloads",0)],
77:[("find data -mindepth 2 -type f | cut -d/ -f2 | sort | uniq -c",1)],
82:[("wc -l < script.sh",0),("grep -c . script.sh",0)],
83:[("find src -type f | sed 's/.*\\.//' | sort | uniq -c",1),("find . -type f | sed 's/.*\\.//' | sort -u",0)],
84:[("find media -type f \\( -name '*.mp4' -o -name '*.mov' \\) -exec stat -f %z {} + | awk '{s+=$1} END {print s}'",1),("du -sh media",0)],
94:[("ls -lS | awk '$5 > 512000'",1),("find . -type f -size +500k -exec ls -lS {} +",0)],
98:[("df /",1)],
66:[("echo $0",1)],
32:[("grep -L 'use strict' **/*.js",1)],
33:[("find . -maxdepth 1 -type l -exec stat -f '%N -> %Y' {} +",1),("ls -l",0)],
48:[("md5 -r inbox/* | sort | uniq -d",0)],
96:[("find . ! -name '*.*'",0),("ls -R | grep -v '\\.'",0)],
79:[("ls -lhS assets/**/*.png | head -1",1),("du -h assets/**/*.png | sort -rh | head -1",1)],
90:[("ls -l report.docx",1),("date -r report.docx",1)],
64:[("readlink app",0),("readlink -f app",1)],
}
with open('alt.jsonl','w') as f:
    exp=[]
    for i,alts in ALT.items():
        c=cases[f'report-{i:04d}']
        for k,(cmd,e) in enumerate(alts):
            d=dict(c); d['id']=f'{c["id"]}-alt{k}-expect{e}'; d['reference']=cmd
            f.write(json.dumps(d)+'\n')
