"""使用已归档的两页正文节点复原选本。不联网。"""
from pathlib import Path
import hashlib,csv,json,re,sys
from collections import Counter
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def split(k,ps):
 p={int(i):v for i,v in ps.items()}
 main=[];ann=[]
 if k=='S0042':
  heads=sorted(i for i,x in p.items()if x[0]=='h2')
  assert len(heads)==14 and heads[0]==339 and heads[-1]==719
  for a,b in zip(heads,heads[1:]+[751]):
   main.append((p[a][1],[i for i in p if a<i<b and p[i][0]=='p'and p[i][1]!='未完待续']))
  ann=[('故事简介',[335]),('连载标记',[i for i in p if p[i][1]=='未完待续'])]
  for x,title in zip(([411,414],[494,497],[513,516],[542,545],[549,552,553],[583,586],[713,716]),'纪年和军衔 新年问答 正反两方 人物与组织 船队与安全 致谢 人物去向'.split()):
   ann.append(('讨论与回复·'+title,x))
 else:
  main=[('紫明楼设宴（编目分段）',list(range(319,367))),('白鹅潭游船（编目分段）',list(range(367,388)))]
  ann=[('改写声明和原题',[314,315,316]),('作者更新提示',[388,389,419,433,442]),('讨论与回复',[i for i in p if i>=390 and p[i][0]=='quote']),('游船段重贴异文',list(range(420,433))+list(range(443,450)))]
 assert sorted(i for _,ls in main+ann for i in ls)==sorted(i for i in p if p[i][0]!="h2"),(set(p)-set(i for _,ls in main+ann for i in ls))
 return main,ann
def build(k,d,write=False):
 raw=json.loads((d/'原页.json').read_bytes());p={int(i):v for i,v in raw['节点'].items()}
 main,ann=split(k,p);result=[];old=[];pos=[]
 def save(path,b):
  if write:
   path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
  assert path.read_bytes()==b
 for cat,items in [('分章',main),('附录',ann)]:
  for j,(name,ids) in enumerate(items,1):
   buf=[];orig=[]
   for i in ids:
    s=p[i][1];orig.append(s)
    if cat=='分章'and k=='S0042'and i==665:
     assert s.count('。””“')==1
     s=s.replace('。””“','。”“')
    if cat=='分章'and k=='S0258'and i==382:
     assert s.replace('广州些货量','广州卸货量')==p[445][1]!=s
     s=p[445][1]
    if cat=='分章'and k=='S0258'and i==387:
     assert buf[-1]=='那';s=buf.pop()+s
    buf.append(s)
   z=('\n'.join(buf)+('\n\n' if cat=='分章' and j<len(items)else '\n')).encode()
   save(d/cat/f'{j:03d}.txt',z)
   pos.append([k,cat,str(j),name,','.join(map(str,ids)),str(len(''.join(z.decode().split()))),sha(z)])
   if cat=='分章':
    old.append('\n'.join(orig));result.append(z)
 save(d/'00 存本.txt',('\n\n'.join(old)+'\n').encode());save(d/'02 整理正文.txt',b''.join(result))
 return pos
if __name__=='__main__':
 allrows=[]
 for k in ('S0042','S0258'):
  allrows.extend(build(k,Path(sys.argv[1])/k))
  witness=Path(__file__).with_name('witness-138.csv')
  with witness.open(encoding='utf-8-sig')as f:
   row,=[x for x in csv.DictReader(f) if x['编号']==k]
  data=(Path(sys.argv[1])/k/'原页.json').read_bytes()
  assert row['归档SHA256']==sha(data)
  obj=json.loads(data)
  assert obj['旧页']==row['快照'] and obj['原响应SHA256']==row['响应SHA256']
  assert str(len(obj['节点']))==row['节点数']and any('/thread-'+row['官坛帖']+'-'in u for u in obj['引用'])
 with Path(__file__).with_name('positions-138.csv').open(encoding='utf-8-sig')as f:
  assert list(csv.reader(f))[1:]==allrows
 print('两部正文与附录原行分配无遗漏，逐件核合')
