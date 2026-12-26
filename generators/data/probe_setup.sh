cat > l.csv <<'X'
id,address,price,beds
1,"12 Oak St, Springfield",285000,3
6,88 Main St,95000,2
X
printf 'a\tb c\td\n1\t2 3\t4\n' > t.tsv
printf '{"debug":true,"n":{"t":1},"list":["a"],"url":"http://x/y"}\n' > a.json
