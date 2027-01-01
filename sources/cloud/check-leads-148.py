"""逐节点核对四部连载旧页存稿，输入授权存档目录。"""
from pathlib import Path
import hashlib,csv,json,re,sys
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def split(k,p):
 ann=[]
 if k=='S0675':groups=[('亚龙湾试车',454,462),('二号车间',464,481),('疗养所',483,514),('三亚的夜晚',515,526),('俱乐部例会',527,560),('广府茶楼',562,571)]
 if k=='S0677':
  groups=[('开篇和批注',460,466),('文秀',471,479),('出发前夜',483,484)]
  ann=[('时间线说明',[481])]
 if k=='S0678':groups=[('南海剪影（一），含编者序与署名',457,473)]
 if k=='S0831':
  groups=[('前言',480,484),('黑尔组织与巴黎起义',486,497)]
  ann=[('作者自述',[475])]
 main=[(t,[i for i in p if a<=i<=b])for t,a,b in groups]
 assert sorted(i for _,ids in main+ann for i in ids)==list(p)
 return main,ann
def build(k,d,write=False):
 raw=json.loads((d/'原页.json').read_bytes());p={int(i):v for i,v in raw['节点'].items()}
 main,ann=split(k,p);res=[];pos=[]
 if k=='S0675':
  def n(i):return ''.join(p[i][1].split())
  assert n(502).endswith(n(507)) and n(503)==n(508) and n(504)==n(509) and n(510).startswith(n(505))
  assert sha(p[469][1].encode())=='313278a84e5849f809cec6d2d4ada3c51283880735fd907c6a6c5a38fef6d25f'
  raw='\n\n'.join('\n'.join(p[i][1]for i in ids)for _,ids in main)+'\n'
  main=[(t,[i for i in ids if i not in (505,507,508,509)]) for t,ids in main]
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
 save(d/'00 存本.txt',raw.encode()if k=='S0675'else b''.join(res))
 save(d/'02 整理正文.txt',b''.join(res))
 return pos
if __name__=='__main__':
 allrows=[]
 for k in ('S0675','S0677','S0678','S0831'):
  allrows.extend(build(k,Path(sys.argv[1])/k))
  witness=Path(__file__).with_name('witness-148.csv')
  with witness.open(encoding='utf-8-sig')as f:
   row,=[x for x in csv.DictReader(f) if x['编号']==k]
  data=(Path(sys.argv[1])/k/'原页.json').read_bytes()
  assert row['归档SHA256']==sha(data)
  obj=json.loads(data)
  assert obj['旧页']==row['快照'] and obj['原响应SHA256']==row['响应SHA256']
  assert str(len(obj['节点']))==row['节点数']and any("/p/"+row["原发号"] in u for u in obj["引用"])
 with Path(__file__).with_name('positions-148.csv').open(encoding='utf-8-sig')as f:
  assert list(csv.reader(f))[1:]==allrows
 print('四部连载逐行分配、原页及分件指纹核合')
