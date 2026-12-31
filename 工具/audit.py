import sys,csv,json,re,unicodedata
from pathlib import Path
from decimal import Decimal as D,ROUND_HALF_UP
if len(sys.argv) not in (2,3): sys.exit('python audit.py DIRECTORY [DECK.pptx]')
root=Path(sys.argv[1])
config=json.loads((root/'project.json').read_text(encoding='utf-8-sig'))
errors=[]
def rows(name,required):
 with (root/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
  reader=csv.DictReader(f)
  if set(required.split())-set(reader.fieldnames or []):sys.exit(name+' 表头缺失')
  result={}
  for n,r in enumerate(reader,2):
   if None in r or None in r.values():sys.exit(f'{name} 行 {n} 列数错误')
   r={k:v.strip() for k,v in r.items()}
   for field in required.split():
    if not r[field]:errors.append(f'{name} 行 {n} 缺 {field}')
   if r['id'] in result:errors.append(name+' 重复ID '+r['id'])
   result[r['id']]=r
  return result
pages=rows('pages','id role title body visual seconds')
ev=rows('evidence','id source kind scope')
for k,r in ev.items():
 if r['kind']=='pct':
  try:
   a,b,v=[D(r[x]) for x in ('numerator','denominator','percent')]
   assert all(x.is_finite() for x in (a,b,v)) and 0<=a<=b and b>0
   expected=(100*a/b).quantize(D(1).scaleb(min(0,v.as_tuple().exponent)),rounding=ROUND_HALF_UP)
   if expected!=v:errors.append(f'{k} 应为 {expected}%')
  except (ArithmeticError,AssertionError,KeyError):errors.append(k+' 百分比字段无效')
if not pages:errors.append('未填写页表')
if config.get('research') and [p['role'] for p in pages.values()][1:2]!=['motivation']:errors.append('检查第二页研究动机')
chapters=config['chapters']
if not chapters:errors.append('请登记目录')
order=[]
seconds=0
for k,r in pages.items():
 c=r.get('chapter')
 if c and c not in chapters:errors.append(k+' 章名未登记')
 if c and c not in order:order.append(c)
 refs=r.get('evidence','')
 if r['role'] in ('result','model','conclusion') and not refs: errors.append(k+' 缺证据')
 for ref in filter(None,map(str.strip,refs.split('|'))):
  if ref not in ev:errors.append(k+' 无法定位 '+ref)
 if not r['seconds'].isdigit():errors.append(k+' 秒数错误')
 else:seconds+=int(r['seconds'])
if order!=chapters:errors.append('章节覆盖或首次出现顺序不符')
if config.get('minutes') is not None and seconds>60*config['minutes']:errors.append('超时')
if len(sys.argv)==3:
 sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
 from check_pptx import inspect
 deck=inspect(Path(sys.argv[2]))
 if len(deck['slides'])!=len(pages):errors.append('成品页数不符')
 def clean(s):return re.sub(r'\s+','',unicodedata.normalize('NFKC',s))
 for (k,r),s in zip(pages.items(),deck['slides']):
  if clean(r['title']) not in clean(s['text_preview']):errors.append(k+' 标题未在页首文字找到，请核对页序')
 for w in deck['warnings']:print('提醒',w)
print(len(pages),'页',seconds,'秒',len(errors),'项待核')
for e in errors:print(e)
sys.exit(int(bool(errors)))
