"""依次传入私库及公库，复查3篇正文、原注、对照选本及历史回执。"""
import hashlib,csv,json,sys,re,io,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('须启用断言')
V,P=map(Path,sys.argv[1:]);C=P/'sources/cloud'
build=__name__=='__assemble__'
D=Path('study368') if build else C
base=D/'raw'if build else V/'cloud/368'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=D/(name+'-368.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
rr=[];books={}
hist={r['编号']:r for r in read(C/'review-002.csv')}
for k,b,num in [('S0191',13,1),('S0415',11,1),('S0650',13,3)]:
 d,=(V/'library').glob('*/分书/'+k+' *')
 book=(d/'02 校读正文.txt').read_bytes()
 assert sha(book)==hist[k]['基线合稿SHA256']
 parts=[]
 for r in read(P/f'sources/collection-{b}-parts.csv'):
  if r['编号']!=k:continue
  main=r['分区']=='正文';j=int(r['顺序'])
  src,=(d/('分件' if main else'附录')).glob(f'{j:03} *.txt')
  a=src.read_bytes()
  assert sha(a)==r['分件 SHA-256'] and len(''.join(a.decode().split()))==int(r['非空白字符'])
  if main:parts.append(a)
  pid=r.get('发文号',r.get('发文号或旧稿定位'))
  assert pid in r['阅读地址']
  rr.append([k,r['作品'],r['分区'],j,r['分件名'],pid,r['日期'],r['非空白字符'],sha(a),r['阅读地址']])
 assert len(parts)==num and b'\n'.join(parts)==book,k
 books[k]=book
emit('serial-posts','编号 作品 分区 顺序 分件名 发文号 日期 非空白字符 分件SHA256 位置',rr)
assert len(rr)==11
ref=(C/'text/N0096/manuscript.txt').read_bytes()
assert sha(ref).startswith('045bf92401c3')
t=norm(books['S0191'].decode());y=norm(ref.decode())
for size in range(1,len(y)+1):
 seq=next((x for i in range(len(t)-size+1)if (x:=t[i:i+size])in y),None)
 if not seq:break
 best=seq
assert '董寒山'in t and '董寒山'not in y
emit('observatory','本号 对照号 正文指纹 对照指纹 最长归一字数 起位 对照起位 同文指纹', [['S0191','N0096',sha(books['S0191']),sha(ref),len(best),t.index(best)+1,y.index(best)+1,sha(best.encode())]])
print('正文附录',len(rr),'最长同文',len(best),flush=True)
logs=[]
for i in range(12):
 b=(base/f'查档/{i}.json').read_bytes();a=json.loads(b)
 assert not a['archived_snapshots']
 k,tid=[('S0191','20371'),('S0415','11641'),('S0650','2143')][i//4]
 assert tid in a['url']
 logs.append([k,i,a['url'],'未返回快照',sha(b)])
assert len({x[2]for x in logs})==12
emit('receipts','编号 档号 入口 结果 回执SHA256',logs)
