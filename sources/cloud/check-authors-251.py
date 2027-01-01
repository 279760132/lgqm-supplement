import sys,csv,hashlib,subprocess,io
from pathlib import Path
if not __debug__:raise SystemExit('启用断言')
P,V=map(Path,sys.argv[1:3]);C=P/'sources/cloud'
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
base=subprocess.check_output(['git','-C',P,'show','bb5187c13092cd50d73c2d45224046ead59dd413:sources/cloud/catalog.csv'])
cc={x['编号']:x for x in csv.DictReader(io.StringIO(base.decode('utf-8-sig')))}
records=[]
wanted={'S0572': '澳宋捕鲸志|捕鲸志|番薯不甜', 'S0575': '大图书馆遇袭|大图书馆袭击|小图图|三水', 'S0582': '航空兵练习生|练习生|航空兵|飞行员', 'S0586': '京津天变|京津|天津|天变', 'S0590': '农业科技|世界第一|农业', 'S0602': '澳宋的心理学|心理学|孩之宝|贝原羊咩咩'}
for k,q in wanted.items():
 x=cc[k]
 for j,y in cc.items():
  if x['署名']!=y['署名'] and (k,j) not in [('S0572','2441'),('S0575','2295'),('S0602','2914')] or y['云端存档']=='仅线索':continue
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

assert len(records)==11 and [(r[3],r[8])for r in records if r[8]!='无']==[('2295','小图图×4、三水×5'),('S0293','农业×3'),('2220','农业×1'),('2914','心理学×5')]
a=next(x for x in rows(C/'annex-014.csv')if x['编号']=='S0293')
b=(V/'cloud/014/S0293/附录/001.txt').read_bytes()
assert hashlib.sha256(b).hexdigest()==a['SHA256'] and 'hCG'in b.decode()and '农业科技'not in b.decode()
if '--export'in sys.argv:
 with open('authors-251.csv','w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('线索 题名 署名 对照号 存稿 存稿署名 核对范围 词项 正文命中 选本行 来源 正文SHA256'.split());w.writerows(records)
else:
 assert records==[list(r.values())for r in rows(C/'authors-251.csv')]
print(len(records),'份对照稿，未见线索全题')
