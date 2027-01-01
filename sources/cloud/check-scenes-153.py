"""逐节点核对四篇旧页存稿，输入授权存档目录。"""
from pathlib import Path
import hashlib,csv,json,re,sys
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def split(k,p):
 ann=[]
 if k=='S0905':groups=[('阵前对答',454,468)]
 if k=='S0906':
  groups=[('议会实录及记录说明',455,526),('推测名单与议员反应',527,569),('后续辩论至保密标记',570,624),('临高日报评论和署名',627,632)]
  ann=[('作者补记',[640,641])]
 if k=='S0907-01':groups=[('一则 · 献参',466,500)]
 if k=='S0907-02':groups=[('一则 · 写信',505,527)]
 main=[(t,[i for i in p if a<=i<=b])for t,a,b in groups]
 assert sorted(i for _,ids in main+ann for i in ids)==list(p)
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
 save(d/'00 存本.txt',('\n\n'.join('\n'.join(p[i][1]for i in ids)for t,ids in main)+'\n').encode())
 save(d/'02 整理正文.txt',b''.join(res))
 return pos
if __name__=='__main__':
 allrows=[]
 for k in ('S0905','S0906','S0907-01','S0907-02'):
  allrows.extend(build(k,Path(sys.argv[1])/k))
  witness=Path(__file__).with_name('witness-153.csv')
  with witness.open(encoding='utf-8-sig')as f:
   row,=[x for x in csv.DictReader(f) if x['编号']==k]
  data=(Path(sys.argv[1])/k/'原页.json').read_bytes()
  assert row['归档SHA256']==sha(data)
  obj=json.loads(data)
  assert obj['旧页']==row['快照'] and obj['原响应SHA256']==row['响应SHA256']
  assert str(len(obj['节点']))==row['节点数']and any("/p/"+row["原发号"] in u for u in obj["引用"])
 with Path(__file__).with_name('positions-153.csv').open(encoding='utf-8-sig')as f:
  assert list(csv.reader(f))[1:]==allrows
 print('四篇逐行分配、原页及分件指纹核合')
def variants(p,c):
 import difflib,unicodedata
 def lines(f):
  a=[re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold()) for t in f.read_text().splitlines()]
  return [t for t in a if t][1:]
 x=lines(p/'S0907-01/02 整理正文.txt');y=lines(c/'text/2182/chapters/015.txt')
 def ratio(a,b):return difflib.SequenceMatcher(None,a,b,autojunk=False).ratio()
 assert len(x)==len(y)==32 and round(ratio(''.join(x),''.join(y)),4)==.8947
 return [[str(j),sha(a.encode()),sha(b.encode()),'%.6f'%ratio(a,b)] for j,(a,b) in enumerate(zip(x,y),1)]
if __name__=='__main__':
 c=Path(__file__).parent
 with (c/'variants-153.csv').open(encoding='utf-8-sig')as f:assert list(csv.reader(f))[1:]==variants(Path(sys.argv[1]),c)
 node=json.loads((Path(sys.argv[1])/'S0906/原页.json').read_text())['节点']
 with (c/'voices-153.csv').open(encoding='utf-8-sig')as f:v=list(csv.DictReader(f))
 assert len(v)==len(node)==83 and sum(r['原页位置']=='议员反应' for r in v)==43
 for r in v:
  role,t=node[r['修订行']]
  assert sha(t.encode())==r['净段SHA256']and (role=='议员反应')==(r['原页位置']=='议员反应')
 print('三十二段异版、八十三处位置核合')
