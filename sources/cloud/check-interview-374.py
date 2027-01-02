"""依次传入私库及公库，从原五行引子复核时码、访谈去码稿与重写本差异。"""
import hashlib,csv,json,sys,re,io,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('须启用断言')
V,P=map(Path,sys.argv[1:]);C=P/'sources/cloud'
build=__name__=='__assemble__'
D=Path('study374') if build else C
base=D/'raw'if build else V/'cloud/374'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=D/(name+'-374.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
k='S0154'
d,=(V/'library').glob('*/分书/S0154 *')
parts=[x for x in read(P/'sources/collection-14-parts.csv') if x['编号']==k]
def load(t,n):
 row,=[r for r in parts if r['分区']==t and int(r['次序'])==n]
 src,=(d/('分件'if t=='正文'else'附录')).glob(f'{n:03} *.txt')
 b=src.read_bytes()
 assert sha(b)==row['分件 SHA-256']
 return b.decode(),row['章节号或发文号'],row['阅读地址']
def save(f,data):
 x=base/'访谈'/f
 if build:x.parent.mkdir(exist_ok=True);x.write_bytes(data)
 assert x.read_bytes()==data
def size(s):return len(''.join(s.split()))
def dg(s):return sha(s.encode())
raw,pid,url=load('附录',1);assert pid=='532623829'and size(raw)==4931
src=raw.splitlines(keepends=True);assert len(src)==5 and not src[1].strip() and not src[3].strip()
x=src[4];ms=list(re.finditer(r'[（(](\d+)[：:](\d+)[)）]',x))
assert len(ms)==226 and not ms[0].start()
a=[];segs=[''];last=-1
for j,m in enumerate(ms,1):
 pos=ms[j].start() if j<len(ms) else len(x)
 rawseg=x[m.end():pos];s=rawseg.strip()
 seconds=int(m[1])*60+int(m[2]);assert int(m[2])<60 and last<seconds and s
 last=seconds
 a.append([k,pid,j,1 if j<=115 else 2,m.group(),seconds,m.start()+1,m.end()+1,pos,size(s),dg(x[m.start():pos]),dg(s)])
 segs.append(s)
assert last==818 and x[ms[114].start():ms[115].start()].strip().endswith('接着说，') and '刚刚' in segs[116]
emit('interview-cues','编号 发文号 序 组 原时码 秒数 第五行标记起位 码后起位 含空白止位 字数 含标记与空白SHA256 去码去两端空白SHA256',a)
def text(i,j,trial=False):
 v=''
 for n in range(i,j+1):
  s=segs[n]
  if trial and n==31:s=s.replace('付波军','伏波军')
  if trial and n==65:s=s.replace('剑桥','舰桥')
  v+=s
  if s.endswith(('。','？','！')) or n==j:v+='\n\n'
 return v
index=[]
for test,name in [(False,'去码'),(True,'试校')]:
 chunks=[]
 for j,(u,v) in enumerate([(1,115),(116,226)],1):
  val=(''.join(src[:4]) if j==1 else '')+text(u,v,test)
  index.append([k,name,j,u,v,a[u-1][4],a[v-1][4],size(val),dg(val),url])
  save(name+f'-{j}.txt',val.encode());chunks.append(val)
 z=''.join(chunks)
 save(name+'-合稿.txt',z.encode())
 if not test:assert ''.join(z.split())==''.join(re.sub(r'[（(]\d+[：:]\d+[)）]','',raw).split())
 index.append([k,name,'合稿',1,226,a[0][4],a[-1][4],size(z),dg(z),url])
emit('interview-parts','编号 版本 组 起序 止序 首时码 末时码 非空白字符 SHA256 来源',index)
facts=[]
for j,t,note in [(31,'付波军','试校伏波军'),(44,'舰桥','同一调查队行进'),(47,'舰桥','登临衔接'),(65,'剑桥','试校舰桥'),(102,'1952年','书刊出版，疑年保留'),(103,'海岸警备队','书刊署方'),(119,'贝恩顿','调查人'),(120,'1650年','访查纪年保留'),(121,'广东全球','登记机构参照'),(160,'伏波军','同船隶属'),(169,'林海光','作者身份'),(171,'两年前','去世相对时间')]:
 assert t in segs[j]
 facts.append([k,'访谈',pid,j,t,note,dg(segs[j]),url])
for n,j,w,reason in [(1,1,'1647年','事件年份'),(1,29,'舰桥','同场景称谓'),(4,65,'1650年','事件文件背景'),(5,1,'1655年','第五章年份'),(5,5,'广东全球','机构名称'),(5,63,'林海光','作者姓名'),(5,73,'1653年','推测去世年份')]:
 y,q,u=load('正文',n);l=y.splitlines()[j-1];assert w in l
 facts.append([k,'重写第'+str(n)+'章',q,j,w,reason,dg(l),u])
emit('interview-witnesses','编号 版本 发文号 访谈序或分件行 核词 用途 段或行SHA256 来源',facts)
print('时码',len(a),'原档',size(raw),'去码',size(z),'证据',len(facts))
