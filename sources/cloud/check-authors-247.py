import sys,csv,hashlib,subprocess,io
from pathlib import Path
if not __debug__:raise SystemExit('启用断言')
P,V=map(Path,sys.argv[1:3]);C=P/'sources/cloud'
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
base=subprocess.check_output(['git','-C',P,'show','7204f9e0e42dcab271ea730fa4994670f91cf4c4:sources/cloud/catalog.csv'])
cc={x['编号']:x for x in csv.DictReader(io.StringIO(base.decode('utf-8-sig')))}
records=[]
wanted={'S0502': 'A计划|Ａ计划|a计划', 'S0506': '立春号|爆炸档案', 'S0509': '修电脑|卢炫|提案', 'S0512': '活死人墓|活死人', 'S0516': '舌尖上的澳宋|中式澳餐|开馆日', 'S0518': '水天一色|水天', 'S0522': '小学生临高角登陆圣迹游记|登陆圣迹|临高角', 'S0527': '换髓|換髓', 'S0529': '临高家书|家书|家書|3788', 'S0530': '潮起蓬勃|蓬勃', 'S0532': '我的元青团|元青团'}
for k,q in wanted.items():
 x=cc[k]
 for j,y in cc.items():
  if x['署名']!=y['署名'] and [k,j]not in [['S0516','2455'],['S0461','2600'],['S0461','2301'],['S0461','S0474']] or y['云端存档']=='仅线索':continue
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

assert len(records)==26 and [(r[0],r[3],r[8],r[9]) for r in records if r[8]!='无']==[('S0529','S0718','家书×3','177、181、273')]
ch=[x for x in rows(C/'chapters-025.csv')if x['编号']=='S0718']
assert [next(x['分件名']for x in ch if int(x['起行'])<=line<=int(x['止行']))for line in [177,181,273]]==['《父家寄子书》','《父家寄子书》','《岳与婿书》']
ann=[x for x in rows(C/'annex-025.csv')if x['编号']=='S0718']
assert len(ann)==4
for i,a in enumerate(ann,1):
 b=(V/'cloud/025/S0718/附录'/f'{i:03}.txt').read_bytes()
 assert hashlib.sha256(b).hexdigest()==a['SHA256'] and '临高家书' not in b.decode() and '3788' not in b.decode()
 if i==3:assert '《海外驻军家书》'in b.decode().splitlines()[18]
if '--export'in sys.argv:
 with open('authors-247.csv','w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('线索 题名 署名 对照号 存稿 存稿署名 核对范围 词项 正文命中 选本行 来源 正文SHA256'.split());w.writerows(records)
else:
 assert records==[list(r.values())for r in rows(C/'authors-247.csv')]
print(len(records),'份对照稿，三处家书用例均未见线索全题')
