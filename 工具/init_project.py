import json,csv,sys
from pathlib import Path
if len(sys.argv)!=2: sys.exit("python init_project.py NEW_DIRECTORY")
root=Path(sys.argv[1])
root.mkdir(parents=True,exist_ok=False)
(root/'project.json').write_text(json.dumps(dict(chapters=[],minutes=None,research=True),indent=2),encoding='utf8')
for name,fields in {
'pages':'id chapter role title body evidence visual notes seconds',
'evidence':'id source kind numerator denominator percent scope',
'assets':'id page file prompt rights version',
'changes':'page feedback action affected status'
}.items():
 with (root/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  csv.writer(f).writerow(fields.split())
print(root.resolve())
