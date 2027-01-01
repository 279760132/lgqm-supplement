"""逐节点核对星空旧页存稿，输入授权存档目录。"""
from pathlib import Path
import hashlib,csv,json,re,sys
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
changes=[
 (479,80,'“','”','第52列起引，转叙述前闭引'),
 (501,20,'"','”','英文应答末接说话人'),
 (506,50,'"','“','叶孟言发言'),
 (506,63,'','”','段末补闭引，下一段换张应宸'),
 *[(507,j,'"','“'if i%2==0 else '”','张应宸三组引语配对')for i,j in enumerate([1,10,27,133,156,277])]]
def split(k,p):
 ann=[]
 assert k=='S0908' and list(p)==list(range(453,513))
 groups=[('夜谈',453,509),('翌日出发',510,512)]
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
   for j0,line in enumerate(ids):
    for ln,idx,old,new,reason in changes:
     if line==ln:
      z0=a[j0]
      assert z0[idx-1:idx-1+len(old)]==old and (old or len(z0)==idx-1)
      a[j0]=z0[:idx-1]+new+z0[idx-1+len(old):]
    assert re.fullmatch(r'[^“”"]*(?:“[^“”"]*”[^“”"]*)*',a[j0]),line
   z=('\n'.join(a)+('\n\n' if cat=='分章'and j<len(items)else '\n')).encode()
   save(d/cat/f'{j:03d}.txt',z)
   pos.append([k,cat,str(j),name,','.join(map(str,ids)),str(len(''.join(z.decode().split()))),sha(z)])
   if cat=='分章':res.append(z)
 save(d/'00 存本.txt',('\n\n'.join('\n'.join(p[i][1]for i in ids)for t,ids in main)+'\n').encode())
 save(d/'02 整理正文.txt',b''.join(res))
 return pos
if __name__=='__main__':
 allrows=[]
 for k in ('S0908',):
  allrows.extend(build(k,Path(sys.argv[1])/k))
  witness=Path(__file__).with_name('witness-156.csv')
  with witness.open(encoding='utf-8-sig')as f:
   row,=[x for x in csv.DictReader(f) if x['编号']==k]
  data=(Path(sys.argv[1])/k/'原页.json').read_bytes()
  assert row['归档SHA256']==sha(data)
  obj=json.loads(data)
  assert obj['旧页']==row['快照'] and obj['原响应SHA256']==row['响应SHA256']
  assert str(len(obj['节点']))==row['节点数']and any("/p/"+row["原发号"] in u for u in obj["引用"])
 with Path(__file__).with_name('positions-156.csv').open(encoding='utf-8-sig')as f:
  assert list(csv.reader(f))[1:]==allrows
 print('星空逐行分配、原页及分件指纹核合')

 with Path(__file__).with_name('quotes-156.csv').open(encoding='utf-8-sig')as f:
  assert list(csv.reader(f))[1:]==[list(map(str,row))for row in changes]
 raw=(Path(sys.argv[1])/k/'00 存本.txt').read_text()
 chosen=(Path(sys.argv[1])/k/'02 整理正文.txt').read_text()
 assert re.sub('[“”"]','',raw)==re.sub('[“”"]','',chosen)
 print('十个引号位置已验，字词未改')
