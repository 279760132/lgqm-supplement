"""依次传入私库及公库，复查3篇正文、原注、试校分件及历史回执。"""
import hashlib,csv,json,sys,re,io,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('须启用断言')
V,P=map(Path,sys.argv[1:]);C=P/'sources/cloud'
build=__name__=='__assemble__'
D=Path('study370') if build else C
base=D/'raw'if build else V/'cloud/370'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=D/(name+'-370.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
rr=[];books={}
hist={r['编号']:r for r in read(C/'review-002.csv')}
fixes={'S0194':[(865,24,'','“','冒号后起引，保留原问号位置')],'S0154':[(97,1,'','“','问句后转叙述'),(151,1,'“','','句首重开'),(171,1,'“','','句首重开')]}
ed=[];xx=[]
def save(f,b):
 if build:f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
 assert f.read_bytes()==b
for k,num in [('S0194',14),('S0020',8),('S0154',5)]:
 d,=(V/'library').glob('*/分书/'+k+' *')
 book=next(d.glob('02 *.txt')).read_bytes()
 assert sha(book)==hist[k]['基线合稿SHA256']
 parts=[];new=[];n=0;changes=[]
 for r in read(P/'sources'/hist[k]['核对表']):
  if r['编号']!=k:continue
  main=r['分区']=='正文';j=int(r.get('顺序',r.get('次序')))
  src,=(d/('分件' if main else'附录')).glob(f'{j:03} *.txt')
  a=src.read_bytes()
  assert sha(a)==r.get('分件 SHA-256',r.get('整理后 SHA256'))
  z=len(''.join(a.decode().split()))
  assert z==int(r.get('非空白字符',r.get('整理后非空白字符')))
  pid=r.get('发文号',r.get('章节号或发文号'));url=r.get('阅读地址',r.get('原帖位置'))
  assert pid in url
  rr.append([k,r['作品'],r['分区'],j,r.get('分件',r.get('题名或定位')),pid,r['日期'],z,sha(a),url])
  if not main:continue
  parts.append(a)
  lines=a.decode().splitlines(True)
  for i,line in enumerate(lines):
   loc=n+i+1
   for target,col,u,v,why in fixes.get(k,[]):
    if loc!=target:continue
    assert line[col-1:col-1+len(u)]==u
    lines[i]=line[:col-1]+v+line[col-1+len(u):]
    ed.append([k,pid,j,loc,i+1,col,u,v,why,sha(line.encode()),sha(lines[i].encode())])
   if k=='S0154' and re.search('XX',line):xx.append([k,pid,j,loc,i+1,'、'.join(re.findall('X{2,}',line)),sha(line.encode())])
   if k=='S0020' and loc==241:
    assert line==lines[i-2] and not lines[i-1].strip() and len(line.strip())==49
    ed.append([k,pid,j,loc,i+1,1,'同239行全段及前空行','','同帖相邻复现，试读留首次',sha(line.encode()),sha(b'')])
    lines[i-1]=lines[i]=''
  b=''.join(lines).encode()
  if b!=a:changes.append([j,pid,sha(a),sha(b)])
  save(base/'试校'/k/'分件'/f'{j:03}.txt',b)
  new.append(b);n+=a.count(b'\n')+1
 assert len(parts)==num and b'\n'.join(parts)==book,k
 b=b'\n'.join(new)
 assert b.decode().count('“')==b.decode().count('”')
 assert k=='S0020' or norm(book.decode())==norm(b.decode())
 save(base/'试校'/k/'试校合稿.txt',b)
 books[k]=(book,b,changes)
 print(k,len(''.join(b.decode().split())),changes[0][:2])
assert len(ed)==5 and len(rr)==38
emit('serial-posts','编号 作品 分区 顺序 分件名 发文号 日期 非空白字符 分件SHA256 位置',rr)
emit('serial-edits','编号 发文号 分件 合稿行 分件行 旧位 旧值或定位 试校 依据 旧行SHA256含行尾 试校行SHA256含行尾',ed)
emit('serial-codes','编号 发文号 分件 合稿行 分件行 保留代号 行SHA256含行尾',xx)
emit('serial-trials','编号 分件 发文号 原分件SHA256 试校分件SHA256 原稿SHA256 试校合稿SHA256 试校非空白字符',[[k,*item,sha(a),sha(b),len(''.join(b.decode().split()))]for k,(a,b,cs)in books.items() for item in cs])
logs=[]
for i in range(18):
 b=(base/f'查档/{i}.json').read_bytes();a=json.loads(b)
 assert not a['archived_snapshots']
 k,tid=[('S0194','14112'),('S0020','21216'),('S0154','20846')][i//4 if i<12 else (0 if i<16 else 1)]
 assert tid in a['url']
 logs.append([k,i,a['url'],'未返回快照',sha(b)])
assert len({x[2]for x in logs})==18
emit('receipts','编号 档号 入口 结果 回执SHA256',logs)
