import sys,csv,hashlib,subprocess,io
from pathlib import Path
if not __debug__:raise SystemExit('启用断言')
P,V=map(Path,sys.argv[1:3]);C=P/'sources/cloud'
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
base=subprocess.check_output(['git','-C',P,'show','c25dbb45a4af2f24c6baef4897cd84564db9c8b0:sources/cloud/catalog.csv'])
cc={x['编号']:x for x in csv.DictReader(io.StringIO(base.decode('utf-8-sig')))}
records=[]
wanted={'S0903':'春秋笔法|春秋筆法','S0904':'优秀的元老|性生活','S0909':'吴南海的妹子|吴南海的袜子|袜子|妹子','S0914':'杰尔|侩子手|刽子手','S0917':'浪木酒|朗姆酒|primero|特供商店'}
authors={'S0903':['米怜'],'S0904':['bonex','bonex / ziming zhang'],'S0909':['bonex2'],'S0914':['马钱袋'],'S0917':['洪璜楠','洪璜楠 / periodista / 鹰从天降 / 南海','洪璜楠（希奇虫子）']}
for k,q in wanted.items():
 x=cc[k]
 for j,y in cc.items():
  if y['署名']not in authors[k] or not y['存本SHA256']:continue
  if y['分类']=='A':f=C/'text'/j/'manuscript.txt'
  else:
   paths=list((V/'cloud').glob('*/'+j+'/*.txt'))
   f=next((p for p in paths if hashlib.sha256(p.read_bytes()).hexdigest()==y['存本SHA256']),None)
  if not f:f=next((p for p in (V/"library").glob("*/分书/"+j+" */02*.txt") if hashlib.sha256(p.read_bytes()).hexdigest()==y["存本SHA256"]),None)
  assert f,j
  b=f.read_bytes();s=b.decode()
  assert y['存本SHA256']==hashlib.sha256(b).hexdigest() and x['作品'] not in s
  if y['分类']=='A':assert b==b''.join(z.read_bytes()for z in sorted((f.parent/'chapters').glob('*.txt')))
  hits='、'.join(t+'×'+str(s.count(t)) for t in q.split('|') if t in s)
  lns='、'.join(str(i) for i,l in enumerate(s.splitlines(),1)if any(t in l for t in q.split('|')))
  records.append([k,x['作品'],x['署名'],j,y['作品'],y['署名'],y['选用范围'],q.replace('|','、'),hits or '无',lns,y['来源'],y['存本SHA256']])

part=[r for r in csv.reader((P/'sources/parts.csv').open(encoding='utf-8-sig')) if r[0]=='S0617']
assert [(x[4],x[6].split('-')[1])for x in part]==[('1','3996'),('2','3993')]
assert '（四）'in part[0][5]and '（五、'in part[1][5]
if '--export'in sys.argv:
 with open('authors-281.csv','w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('线索 题名 署名 对照号 存稿 存稿署名 核对范围 词项 正文命中 选本行 来源 正文SHA256'.split());w.writerows(records)
else:
 assert records==[list(r.values())for r in rows(C/'authors-281.csv')]
print(len(records),'份对照稿，未见线索全题')
