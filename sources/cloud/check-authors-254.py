import sys,csv,hashlib,subprocess,io
from pathlib import Path
if not __debug__:raise SystemExit('启用断言')
P,V=map(Path,sys.argv[1:3]);C=P/'sources/cloud'
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
base=subprocess.check_output(['git','-C',P,'show','5dc04a4f30ae1e2686ae8efd26be3bbd4b27c119:sources/cloud/catalog.csv'])
cc={x['编号']:x for x in csv.DictReader(io.StringIO(base.decode('utf-8-sig')))}
records=[]
wanted={'S0608': '大鹏所城|合理负担|大鹏', 'S0609': '外劳时光|外劳', 'S0613': '粤东战役|粤东', 'S0614': '山巅之城|山巅', 'S0617': '邢二|刑二|邢二杂谈', 'S0619': '兽医安化生|安化生|兽医', 'S0620': '临高追凶|追凶|追兇', 'S0623': '1637年7月9日|马袅钢铁厂|大罢工|罢工', 'S0626': '烟屋|煙屋', 'S0628': '行走在光暗之间|帝国化学工业|化学工业'}
for k,q in wanted.items():
 x=cc[k]
 for j,y in cc.items():
  if x['署名']!=y['署名'] or y['云端存档']=='仅线索':continue
  if y['分类']=='A':f=C/'text'/j/'manuscript.txt'
  elif j=='S0644':f=next((V/'library').glob('*十三辑/分书/S0644 */02 校读正文.txt'))
  else:
   paths=list((V/'cloud').glob('*/'+j+'/*.txt'))
   f=next((p for p in paths if hashlib.sha256(p.read_bytes()).hexdigest()==y['存本SHA256']),None)
  assert f
  b=f.read_bytes();s=b.decode()
  assert y['存本SHA256']==hashlib.sha256(b).hexdigest() and x['作品'] not in s
  if y['分类']=='A':assert b==b''.join(z.read_bytes()for z in sorted((f.parent/'chapters').glob('*.txt')))
  hits='、'.join(t+'×'+str(s.count(t)) for t in q.split('|') if t in s)
  lns='、'.join(str(i) for i,l in enumerate(s.splitlines(),1)if any(t in l for t in q.split('|')))
  records.append([k,x['作品'],x['署名'],j,y['作品'],y['署名'],y['选用范围'],q.replace('|','、'),hits or '无',lns,y['来源'],y['存本SHA256']])

assert len(records)==28 and all(r[8]=='无'for r in records)
assert cc['S0618']['作品']==cc['S0629']['作品'] and cc['S0618']['署名']!=cc['S0629']['署名']
part=[r for r in csv.reader((P/'sources/parts.csv').open(encoding='utf-8-sig')) if r[0]=='S0617']
assert [(x[4],x[6].split('-')[1])for x in part]==[('1','3996'),('2','3993')]
assert '（四）'in part[0][5]and '（五、'in part[1][5]
if '--export'in sys.argv:
 with open('authors-254.csv','w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('线索 题名 署名 对照号 存稿 存稿署名 核对范围 词项 正文命中 选本行 来源 正文SHA256'.split());w.writerows(records)
else:
 assert records==[list(r.values())for r in rows(C/'authors-254.csv')]
print(len(records),'份对照稿，未见线索全题')
