"""逐节点核对七篇旧页存稿，输入授权存档目录。"""
from pathlib import Path
import hashlib,csv,json,re,sys
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def split(k,p):
 ann=[]
 if k=='S0898':groups=[('署名报告与基本情况',453,465),('学习考察的主要收获',466,468)]
 if k=='S0899':groups=[('临高时报广州电',454,463)]
 if k=='S0900':
  groups=[('王洛宾元老在三亚',474,488),('作者简介与编辑按',493,494)]
  ann=[('鸣谢',[502,503])]
 if k=='S0901':groups=[('张家村',454,489),('姐弟',490,530)]
 if k=='2353':groups=[('谁都不是傻子',454,491)]
 if k=='S0733-01':groups=[('接龙一则',555,590)]
 if k=='S0733-02':groups=[('接龙二则',595,615)]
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
 save(d/'00 存本.txt',b''.join(res))
 save(d/'02 整理正文.txt',b''.join(res))
 return pos
if __name__=='__main__':
 allrows=[]
 for k in ('S0898','S0899','S0900','S0901','2353','S0733-01','S0733-02'):
  allrows.extend(build(k,Path(sys.argv[1])/k))
  witness=Path(__file__).with_name('witness-152.csv')
  with witness.open(encoding='utf-8-sig')as f:
   row,=[x for x in csv.DictReader(f) if x['编号']==k]
  data=(Path(sys.argv[1])/k/'原页.json').read_bytes()
  assert row['归档SHA256']==sha(data)
  obj=json.loads(data)
  assert obj['旧页']==row['快照'] and obj['原响应SHA256']==row['响应SHA256']
  assert str(len(obj['节点']))==row['节点数']and any("/p/"+row["原发号"] in u for u in obj["引用"])
 with Path(__file__).with_name('positions-152.csv').open(encoding='utf-8-sig')as f:
  assert list(csv.reader(f))[1:]==allrows
 print('七篇逐行分配、原页及分件指纹核合')
 if len(sys.argv)>2:
  import subprocess,unicodedata
  priv,pub,north,orig=map(Path,sys.argv[1:5])
  def nm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
  def get(k):return nm((priv/k/'02 整理正文.txt').read_text())
  def current(k):return nm((pub/'text'/k/'manuscript.txt').read_text())
  w=json.loads((priv/'main-781.json').read_text())
  assert w['549']=='完'and nm(''.join(w.values()))==current('S0733') and len(current('S0733'))==5890
  assert get('2353')==current('2353')[:1750]
  lines=subprocess.check_output(['git','-C',north,'show','d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa:content/beichao/684476.md']).decode().splitlines()
  assert '波尔布特'in lines[169] and get('S0733-01')[10:]==nm(''.join(lines[173:234])) and len(get('S0733-01'))==1542
  v=nm((orig/'content/0007/0088.md').read_text().split('---',2)[-1])
  assert get('S0899')[556:604]==v[836:884] and len(get('S0899'))==1241
  with Path(__file__).with_name('queries-152.csv').open(encoding='utf-8-sig')as f:
   rs=list(csv.DictReader(f));assert len(rs)==11 and sum(bool(z['快照UTC']) for z in rs)==8
   for z in rs:
    b=(priv/'回执'/('idx'+z['目录序号']+'.json')).read_bytes()
    assert sha(b)==z['回执SHA256']and json.loads(b)['url']==z['入口']
  print('已核两处同版、接龙首则、正篇同文及11份查档回执')
