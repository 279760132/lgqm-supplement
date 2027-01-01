import sys,csv,hashlib,subprocess,io
from pathlib import Path
if not __debug__:raise SystemExit('启用断言')
P,V=map(Path,sys.argv[1:3]);C=P/'sources/cloud'
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
base=subprocess.check_output(['git','-C',P,'show','5dc04a4f30ae1e2686ae8efd26be3bbd4b27c119:sources/cloud/catalog.csv'])
cc={x['编号']:x for x in csv.DictReader(io.StringIO(base.decode('utf-8-sig')))}
records=[]
wanted={'S0636': '毕生案|王企益|乱点鸳鸯', 'S0645': '黑旗舰队|无名逆流|無名逆流', 'S0648': '7-11|小老板|小老闆', 'S0649': '天妇罗|天婦羅', 'S0661': '一百万种死法|百万种|死法', 'S0662': '林百户|林百戶|锦衣卫', 'S0240-5': '飒丽雅|萨莉亚|萨莉雅|飒莉雅|风味餐厅'}
for k,q in wanted.items():
 x=cc[k]
 for j,y in cc.items():
  if x['署名']!=y['署名'] or y['云端存档']=='仅线索':continue
  if y['分类']=='A':f=C/'text'/j/'manuscript.txt'
  elif j=='S0644':f=next((V/'library').glob('*十三辑/分书/S0644 */02 校读正文.txt'))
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
ann=[x for x in rows(C/'annex-021.csv')if x['编号']=='S0240-1']
assert len(ann)==2 and len(records)==20
for i,z in enumerate(ann,1):
 b=(V/f'cloud/021/S0240-1/附录/{i:03}.txt').read_bytes()
 assert z['SHA256']==hashlib.sha256(b).hexdigest()
 if i==1:
  assert z['来源']==cc['S0240-5']['来源'] and b.decode().strip()=='预告：'+cc['S0240-5']['作品']
 else:assert '金拱门'in b.decode() and z['分件名']=='餐厅设定补充'
assert all('无名逆流'not in r[8]and '林百户'not in r[8] for r in records)
if '--export'in sys.argv:
 with open('authors-259.csv','w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('线索 题名 署名 对照号 存稿 存稿署名 核对范围 词项 正文命中 选本行 来源 正文SHA256'.split());w.writerows(records)
else:
 assert records==[list(r.values())for r in rows(C/'authors-259.csv')]
print(len(records),'份对照稿，未见线索全题')
