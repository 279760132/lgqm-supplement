"""传入私存库和公库。复验第十四辑和038选本的两部十七件正文、五份附录和第四章引号。"""
import hashlib,csv,json,sys,re,io,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('须启用断言')
V,P=map(Path,sys.argv[1:]);C=P/'sources/cloud'
build=__name__=='__assemble__'
D=Path('study393') if build else C
base=D/'raw'if build else V/'cloud/393'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=D/(name+'-393.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
rr=[];bodies={};ann={};info={};counts={}
for k in ['S0032','S0079']:
 root=V/'cloud/038'/k
 origin,=V.glob('library/*/分书/'+k+' *')
 parts=[]
 for r in read(P/'sources/collection-14-parts.csv'):
  if r['编号']!=k:continue
  i=int(r['次序']);t=r['分区'];pid=r['章节号或发文号']
  p,=(origin/('分件'if t=='正文'else '附录')).glob(f'{i:03} *.txt')
  b=p.read_bytes();assert sha(b)==r['分件 SHA-256']
  f=(root/('分章'if t=='正文'else '附录')/f'{i:03}.txt').read_bytes()
  table=read(C/(('chapters'if t=='正文'else 'annex')+'-038.csv'))
  row,=[z for z in table if z['编号']==k and z['顺序']==str(i)]
  assert sha(f)==row['SHA256']
  info[pid]=(k,t,i,r['日期'])
  if t=='正文':
   assert i==len(parts)+1
   parts.append(f)
  else:ann[pid]=f.decode()
  rr.append([k,t,i,pid,r['位置'],r['日期'],sha(b),sha(f),r['阅读地址']])
 book=b''.join(parts)
 assert book==(root/'02 整理正文.txt').read_bytes()
 assert sha(book)==next(r['存本SHA256']for r in read(C/'catalog.csv')if r['编号']==k)
 bodies[k]=book;counts[k]=len(parts)
assert counts=={'S0032':7,'S0079':10}and len(ann)==5
assert '未经允许，禁止转载'in ann['532657696']and '未经本人同意'in ann['532650073']
assert 'AI 辅助创作' in (P/'sources/collection-14-review.csv').read_text(encoding='utf-8-sig').split('S0079,香江枭雄')[1].splitlines()[0]
assert info['532649984'][3]<info['532650073'][3]<info['532650080'][3]
emit('deng-posts','编号 分区 顺序 发文号 旧楼 发文时间 十四辑SHA256 选件SHA256 来源',rr)
rr=[]
for k,pid in [('S0032','532657696'),('S0079','532650073')]:
 for n,line in enumerate(ann[pid].splitlines(),1):
  m=re.match(r'^第([一二三四五六七八九十])章',line)
  if not m:continue
  j=' 一二三四五六七八九十'.index(m[1])
  indexes=([j]if j<8 else [])if k=='S0032'else([8,9]if j==8 else [10]if j==9 else [j])
  chosen=[q for q,(a,t,i,_) in info.items() if k==a and t=='正文' and i in indexes]
  assert len(chosen)==len(indexes)
  rr.append([k,pid,n,line,'、'.join(map(str,indexes)),'、'.join(chosen),'实收'if chosen else '缺正文'])
assert len(rr)==19 and sum(x[-1]=='缺正文'for x in rr)==3
emit('deng-toc','编号 目录发文号 目录行 题名 实收件 实收发文号 核查',rr)
book=bodies['S0032'];lines=book.decode().splitlines(True);s=lines[860]
part=(V/'cloud/038/S0032/分章/004.txt').read_text().splitlines(True)
assert part[234]==s and s.count('“')==2 and s.count('”')==1
pos=s.rindex('“');t=s[:pos]+'”'+s[pos:]
part[234]=lines[860]=t
trial=''.join(part).encode();f=base/'第四章引号试校.txt'
if build:f.write_bytes(trial)
assert trial==f.read_bytes()
emit('deng-trial','编号 发文号 分件行 整稿行 插入位 试加 原行SHA256 试校行SHA256 试校分件SHA256 试校合本SHA256',[
 ['S0032','532658673',235,861,pos+1,'”',sha(s.encode()),sha(t.encode()),sha(trial),sha(''.join(lines).encode())]])
rr=[]
for i,(k,u,ts)in enumerate(json.loads((base/'entries.json').read_text())):
 b=(base/'查档'/f'{i}.json').read_bytes();o=json.loads(b)
 assert o['url']=='https://lgqmonline.top/'+u and o['timestamp']==ts and not o['archived_snapshots']
 rr.append([k,i,o['url'],ts,'未返回快照',sha(b)])
emit('receipts','编号 回执号 查档地址 目标日期 结果 回执SHA256',rr)
print('393 题录19项，正文17件，附录5件，第四章引号试校核合')
