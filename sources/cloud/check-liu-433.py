"""复核同署交叉线索和存档查询，参数为补遗库和私库根。"""
from pathlib import Path
import csv,sys,json,hashlib
if not __debug__:raise SystemExit('请启用断言')
p,v=map(Path,sys.argv[1:]);c=p/'sources/cloud'
d=Path(__file__).resolve().parent
make=__name__=='__assemble__'
def sha(x):return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def check(n,vals):
 path=d/(n+'-433.csv')
 if make:
  with path.open('w',encoding='utf-8-sig',newline='')as f:
   w=csv.DictWriter(f,list(vals[0]),lineterminator='\n');w.writeheader();w.writerows(vals)
 assert rows(path)==vals
 print(n,len(vals))
books={r['编号']:r for r in rows(c/'catalog.csv') if r['署名']=='刘明传123456'}
leads=('S0045','S0041','S0136','S0027')
proof=[];record=[];refs=[]
for k in leads:
 r=books[k];url=r['来源'];title=r['作品']
 b=(v/'library/临高启明同人底稿总集/阅览'/(k+'.html')).read_bytes()
 t=b.decode()
 assert t.count('<section')==1 and '主题入口，未逐楼核章' in t and url in t and title in t and r['署名'] in t
 assert not r['存本SHA256'] and r['分类']=='E'
 proof.append(dict(编号=k,题名=title,署名=r['署名'],来源=url,字节=str(len(b)),旧阅览页SHA256=sha(b),结论='仅主题入口，未逐楼核章'))
for j,k in enumerate((*leads,'S0045','S0045')):
 b=((d if make else v/'cloud/433')/'records'/f'{j}.json').read_bytes()
 r=json.loads(b);u=r['u'];a=r['response']
 assert r['k']==k and a['url']==u and a['archived_snapshots']=={} and a['timestamp']=='20261231' and books[k]['来源'].split('-')[1]in u
 record.append(dict(编号=k,查询号=str(j),查档地址=u,查询时间=r['time'],目标日期=a['timestamp'],结果='未返回快照',回执SHA256=sha(b)))
for k in ('S0043','S0054'):
 b=(c/'text'/k/'manuscript.txt').read_bytes();s=b.decode()
 assert sha(b)==books[k]['存本SHA256']
 assert [s.count(books[j]['作品'])for j in leads]==([1,0,0,0]if k=='S0043'else[0,0,0,0])
 if k=='S0054':continue
 ch=[r for r in rows(c/'chapters-043.csv')if r['编号']==k]
 assert [i for i,t in enumerate(s.splitlines(),1)if '舔狗'in t or '刘明传'in t]==[211,217,1667,2103]
 for i,m in [(211,'作者自注另篇主角及其两个职务'),(217,'刘明与女元老'),(1667,'归化民劳作议论'),(2103,'路佳的积蓄')]:
  x,=[z for z in ch if int(z['起行'])<=i<=int(z['止行'])]
  t=s.splitlines()[i-1]
  if i==211:assert '我的另一篇同人《刘明传》里的主角' in t and '宣传口办公室主任' in t and '临高时报副主编' in t
  refs.append(dict(待查编号='S0045' if i==211 else 'S0041',对照编号=k,行号=str(i),分件=x['顺序'],定位=m,行SHA256=sha(t),来源=x['来源']))
check('liu-links',proof);check('liu-lines',refs);check('receipts',record)
