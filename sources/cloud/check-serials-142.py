"""从授权存档的正文节点还原两篇，复核题签及逐行覆盖。"""
from pathlib import Path
import hashlib,csv,json,re,sys
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def split(k,p):
 heads=sorted(i for i,x in p.items()if x[0]=='h2')
 if k=='S0508':
  assert len(heads)==7 and heads[0]==321 and heads[-1]==520
  ann=[('作者前言与扩写说明',list(range(303,308))),('第五章备注一、二',[483])]
 else:
  assert len(heads)==37 and heads[0]==406 and heads[-1]==1214
  name=p[335][1].split('——')[0]
  assert p[552][1].endswith(name) and name=='第十一章 巴尔达齐的苦恼'
  heads.insert(11,552)
  ann=[('作者简介和改题说明',[322]),('原目录及楼号',list(range(323,363))),('讨论致谢与骑兵编制',[462,463]),('第十一章题前插话',[552]),('卷间提示',[596])]
 exclude={i for _,a in ann for i in a}
 main=[]
 for i,j in zip(heads,heads[1:]+[max(p)+1]):
  main.append((name if i==552 else p[i][1],[a for a in p if i<a<j and a not in exclude]))
 assert sorted(i for _,ids in main+ann for i in ids)==[i for i in p if p[i][0]!='h2']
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
   a=[p[i][1]if i!=552 else p[i][1].split('第十一章')[0]for i in ids]
   z=('\n'.join(a)+('\n\n' if cat=='分章'and j<len(items)else '\n')).encode()
   save(d/cat/f'{j:03d}.txt',z)
   pos.append([k,cat,str(j),name,','.join(map(str,ids)),str(len(''.join(z.decode().split()))),sha(z)])
   if cat=='分章':res.append(z)
 for n in ('00 存本.txt','02 整理正文.txt'):save(d/n,b''.join(res))
 return pos
if __name__=='__main__':
 allrows=[]
 for k in ('S0508','S0515'):
  allrows.extend(build(k,Path(sys.argv[1])/k))
  witness=Path(__file__).with_name('witness-142.csv')
  with witness.open(encoding='utf-8-sig')as f:
   row,=[x for x in csv.DictReader(f) if x['编号']==k]
  data=(Path(sys.argv[1])/k/'原页.json').read_bytes()
  assert row['归档SHA256']==sha(data)
  obj=json.loads(data)
  assert obj['旧页']==row['快照'] and obj['原响应SHA256']==row['响应SHA256']
  assert str(len(obj['节点']))==row['节点数']and any('/thread-'+row['官坛帖']+'-'in u for u in obj['引用'])
 with Path(__file__).with_name('positions-142.csv').open(encoding='utf-8-sig')as f:
  assert list(csv.reader(f))[1:]==allrows
 print('两部正文与附录原行分配无遗漏，逐件核合')
