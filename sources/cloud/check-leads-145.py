"""逐节点核对秘密报告与协会篇旧页存稿，输入授权存档目录。"""
from pathlib import Path
import hashlib,csv,json,re,sys
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def split(k,p):
 if k=='S0826':
  main=[('二十大与秘密报告',[455,457,459,460,463,464,465,466]),('两处正篇引证',[471]+list(range(474,489)))]
 else:
  main=[('临高有意义的一天——在多铆蒸刚协会',[459,466,469]+list(range(470,485))+list(range(488,492))+[497])]
 ann=[]
 assert sorted(i for _,ids in main for i in ids)==list(p)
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
 for k in ('S0826','S0828'):
  allrows.extend(build(k,Path(sys.argv[1])/k))
  witness=Path(__file__).with_name('witness-145.csv')
  with witness.open(encoding='utf-8-sig')as f:
   row,=[x for x in csv.DictReader(f) if x['编号']==k]
  data=(Path(sys.argv[1])/k/'原页.json').read_bytes()
  assert row['归档SHA256']==sha(data)
  obj=json.loads(data)
  assert obj['旧页']==row['快照'] and obj['原响应SHA256']==row['响应SHA256']
  assert str(len(obj['节点']))==row['节点数']and any("/p/"+row["原发号"] in u for u in obj["引用"])
 with Path(__file__).with_name('positions-145.csv').open(encoding='utf-8-sig')as f:
  assert list(csv.reader(f))[1:]==allrows
 print('两部正文原行分配无遗漏，逐件核合')
 if len(sys.argv)>2:
  import unicodedata
  def n(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
  src=n((Path(sys.argv[1])/'S0826/02 整理正文.txt').read_text())
  for j,places in [('0318',[(1140,2299,21),(1162,2320,29)]),('0344',[(642,521,187),(830,708,82),(913,790,132),(1049,926,37)])]:
   s=n((Path(sys.argv[2])/'content/0003'/(j+'.md')).read_text().split('---',2)[-1])
   for i,a,z in places:assert src[i:i+z]==s[a:a+z] and len(src[i:i+z])==z
  print('正篇两节六处原文均保留')
