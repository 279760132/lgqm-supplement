import sys,csv,hashlib,subprocess,io
from pathlib import Path
if not __debug__:raise SystemExit('启用断言')
P,V=map(Path,sys.argv[1:3]);C=P/'sources/cloud'
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
base=subprocess.check_output(['git','-C',P,'show','f8beba72d6211c173fb48128a5d98cd54f290463:sources/cloud/catalog.csv'])
cc={x['编号']:x for x in csv.DictReader(io.StringIO(base.decode('utf-8-sig')))}
records=[]
wanted={'S0536': '楚河在1635|楚河|锄禾|鋤禾', 'S0540': '张机器出差|张机器|出差', 'S0549': '百仞城的幽灵|河边的女尸|女尸|幽灵', 'S0550': '长风之始|长风', 'S0552': '女元老醉酒|醉酒|女元老', 'S0554': '李陌刀|蓟州|练新军', 'S0557': '黑镜|黑鏡', 'S0558': '青丘故事|青丘'}
for k,q in wanted.items():
 x=cc[k]
 for j,y in cc.items():
  if x['署名']!=y['署名'] or y['云端存档']=='仅线索':continue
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

assert len(records)==14 and [(r[3],r[8])for r in records if r[8]!='无']==[('S0348','楚河×7'),('S0508','楚河×118'),('S0553','女元老×1')]
for tag,k,terms in [('142','S0508',['南洋公司融资','扩写']),('009','S0553',['乌小嬅','女元老醉酒'])]:
 a=next(x for x in rows(C/f'annex-{tag}.csv') if x['编号']==k)
 b=(V/'cloud'/tag/k/'附录/001.txt').read_bytes()
 assert hashlib.sha256(b).hexdigest()==a['SHA256'] and all(t in b.decode()for t in terms)
 assert '楚河在1635'not in b.decode()
if '--export'in sys.argv:
 with open('authors-248.csv','w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('线索 题名 署名 对照号 存稿 存稿署名 核对范围 词项 正文命中 选本行 来源 正文SHA256'.split());w.writerows(records)
else:
 assert records==[list(r.values())for r in rows(C/'authors-248.csv')]
print(len(records),'份对照稿，未见线索全题')
