"""逐节点核对气象中心与南京篇旧页存稿，输入授权存档目录。"""
from pathlib import Path
import hashlib,csv,json,re,sys
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def split(k,p):
 if k=='S0816':
  main=[('高山岭气象中心',list(range(497,514)))]
  ann=[('作者说明与引用要求',[485,486,487,488,490]),('第五卷第一百七十节修正建议稿',[517]+list(range(520,531)))]
 else:
  main=[('中华门（编目分段）',list(range(473,481))),('战役背景（编目分段）',[i for i in p if 485<=i<=503]),('定远号（编目分段）',list(range(508,536)))]
  ann=[]
 assert sorted(i for _,ids in main+ann for i in ids)==[i for i in p if i!=494]
 return main,ann
def build(k,d,write=False):
 raw=json.loads((d/'原页.json').read_bytes());p={int(i):v for i,v in raw['节点'].items()}
 main,ann=split(k,p);res=[];pos=[]
 def save(path,b):
  if write:
   path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
  assert path.read_bytes()==b
 for cat,items in [('分章',main),('附录',ann)]:
  for j,(name,ids) in enumerate(items,1):
   assert ids
   a=[p[i][1]for i in ids]
   z=('\n'.join(a)+('\n\n' if cat=='分章'and j<len(items)else '\n')).encode()
   save(d/cat/f'{j:03d}.txt',z)
   pos.append([k,cat,str(j),name,','.join(map(str,ids)),str(len(''.join(z.decode().split()))),sha(z)])
   if cat=='分章':res.append(z)
 for n in ('00 存本.txt','02 整理正文.txt'):save(d/n,b''.join(res))
 return pos
if __name__=='__main__':
 allrows=[]
 for k in ('S0816','S0858'):
  allrows.extend(build(k,Path(sys.argv[1])/k))
  witness=Path(__file__).with_name('witness-144.csv')
  with witness.open(encoding='utf-8-sig')as f:
   row,=[x for x in csv.DictReader(f) if x['编号']==k]
  data=(Path(sys.argv[1])/k/'原页.json').read_bytes()
  assert row['归档SHA256']==sha(data)
  obj=json.loads(data)
  assert obj['旧页']==row['快照'] and obj['原响应SHA256']==row['响应SHA256']
  assert str(len(obj['节点']))==row['节点数']and any("/p/"+row["贴吧帖"] in u for u in obj["引用"])
 with Path(__file__).with_name('positions-144.csv').open(encoding='utf-8-sig')as f:
  assert list(csv.reader(f))[1:]==allrows
 print('两部正文与附录原行分配无遗漏，逐件核合')
