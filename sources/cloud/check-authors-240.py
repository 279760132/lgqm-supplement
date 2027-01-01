import sys,csv,hashlib,subprocess,io
from pathlib import Path
if not __debug__:raise SystemExit('启用断言')
P,V=map(Path,sys.argv[1:3]);C=P/'sources/cloud'
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
base=subprocess.check_output(['git','-C',P,'show','e395363df54fdcbe6e510b69534a5c98247018c8:sources/cloud/catalog.csv'])
cc={x['编号']:x for x in csv.DictReader(io.StringIO(base.decode('utf-8-sig')))}
records=[]
wanted={'S0459':'开馆日|开馆|文物猎人|文博院','S0461':'新灵珊寺|灵珊寺','S0462':'喷气推进实验室|喷气推进|实验室','S0466':'何昭昭的工作手札|何昭昭|手札|工作手','S0471':'本初子午线|格林威治','S0472':'季风帝国|季风','S0473':'杜雯的转变|杜雯|鸿鹄|彩虹营','S0491':'知更玫瑰|噎鸣计划|南美','S0493':'超级奶爸|奶爸','S0495':'护卫总局新来的年轻人|护卫总局|新来的|杰尔|刽子手|侩子手'}
for k,q in wanted.items():
 x=cc[k]
 for j,y in cc.items():
  if x['署名']!=y['署名'] and [k,j]not in [['S0459','2455'],['S0461','2600'],['S0461','2301'],['S0461','S0474']] or y['云端存档']=='仅线索':continue
  if y['分类']=='A':f=C/'text'/j/'manuscript.txt'
  elif j=='S0762':f=next((V/'library').glob('*编校/*/*/S0762 */02 正文.txt'))
  else:
   paths=list((V/'cloud').glob('*/'+j+'/*.txt'))
   f=next((p for p in paths if hashlib.sha256(p.read_bytes()).hexdigest()==y['存本SHA256']),None)
  b=f.read_bytes();s=b.decode()
  assert y['存本SHA256']==hashlib.sha256(b).hexdigest() and x['作品'] not in s
  if y['分类']=='A':assert b==b''.join(z.read_bytes()for z in sorted((f.parent/'chapters').glob('*.txt')))
  hits='、'.join(t+'×'+str(s.count(t)) for t in q.split('|') if t in s)
  lns='、'.join(str(i) for i,l in enumerate(s.splitlines(),1)if any(t in l for t in q.split('|')))
  records.append([k,x['作品'],x['署名'],j,y['作品'],y['署名'],y['选用范围'],q.replace('|','、'),hits or '无',lns,y['来源'],y['存本SHA256']])
assert len(records)==29
assert {x[3]:x[8] for x in records if x[8]!='无'}=={'S0253':'何昭昭×32','2455':'文博院×2','S0481':'新来的×1'}
a=(V/'cloud/018/S0253/附录/001.txt').read_bytes()
assert hashlib.sha256(a).hexdigest()==next(r for r in rows(C/'annex-018.csv')if r['编号']=='S0253')['SHA256']
assert '私设' in a.decode() and '工作手札' not in a.decode()
if '--export'in sys.argv:
 with open('authors-240.csv','w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('线索 题名 署名 对照号 存稿 存稿署名 核对范围 词项 正文命中 选本行 来源 正文SHA256'.split());w.writerows(records)
else:
 assert records==[list(r.values())for r in rows(C/'authors-240.csv')]
print(len(records),'份对照稿，三种局部命中均未见线索全题')
