"""依次传入私库及公库，核对过年三的跨卷情节、作者声明、同名篇和查档回执。"""
import hashlib,csv,json,sys,re,io,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('须启用断言')
V,P=map(Path,sys.argv[1:]);C=P/'sources/cloud'
build=__name__=='__assemble__'
D=Path('study386') if build else C
base=D/'raw'if build else V/'cloud/386'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=D/(name+'-386.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
import collections
rr=[];idx={r['编号']:r for r in read(C/'text/index.csv')};works={}
for k in ['S0121-3','S0118','2298']:
 root=C/'text'/k
 b=(root/'manuscript.txt').read_bytes()
 parts=sorted((root/'chapters').glob('*.txt'))
 assert sha(b)==idx[k]['选本SHA256'] and b==b''.join(p.read_bytes() for p in parts)
 works[k]=b.decode()
works['2298-05']=(C/'text/2298/chapters/005.txt').read_text()
parts={}
for k,num in [('S0121-3',10),('S0118',3)]:
 root,=V.glob('library/*/分书/'+k+' *')
 for r in read(P/f'sources/collection-{num}-parts.csv'):
  if r['编号']!=k:continue
  i=int(r['顺序']);section=r['分区'];post=r.get('发文号') or r['章节或发文号']
  original,=(root/('分件'if section=='正文'else '附录')).glob(f'{i:03d} *.txt')
  assert sha(original.read_bytes())==r['分件 SHA-256']
  if section=='正文':parts[k,i]=post
  else:
   if k=='S0118':assert '独立短篇' in original.read_text() and '过年' in original.read_text()
   if post=='532635204':assert '大纲'in original.read_text() and '完结'in original.read_text()
  rr.append([k,r['日期'],post,section,i,r['分件 SHA-256'],r['阅读地址']])
assert len(rr)==46 and len(parts)==42
emit('umikey-timeline','编号 发文日期 发文号 分区 顺序 原件SHA256 来源',sorted(rr,key=lambda r:int(r[2])))
ch=[r for r in read(C/'chapters-043.csv') if r['编号']=='S0121-3']
text=works['S0121-3'].splitlines();rr=[]
for n,w,msg in [(3,'信宜','开篇人事关系转出信宜'),(5,'李敬智','信宜家族与筹资'),(105,'信宜','交代李敬智职务'),(139,'赈灾','年头赈灾回忆，唱歌动作及曲名'),(231,'刘大安','四王庄行动'),(629,'一曲','吹笛动作'),(1209,'唱着','行路唱歌，沿用043校记'),(1541,'刘大安','与李敬智同段'),(1553,'永平实业','机构名在第三部出现'),(1581,'永平实业','机构名再现'),(1669,'北直隶战局','第三部末段已点出第四部题名中的战局')]:
 s=text[n-1];r,=[r for r in ch if int(r['起行'])<=n<=int(r['止行'])]
 i=int(r['顺序']);pid=parts['S0121-3',i]
 assert pid in r['来源']
 rr.append(['S0121-3',i,pid,n,s.index(w)+1,w,msg,sha(s.encode()),r['来源']])
emit('umikey-links','编号 章次 发文号 合行 起位 用语 核查结论 行SHA256 来源',rr)
def longest(x,y):
 x=norm(x);y=norm(y);l=0;h=min(len(x),len(y))+1
 while h>l+1:
  m=(l+h)//2;g={y[i:i+m] for i in range(len(y)-m+1)}
  if any(x[i:i+m]in g for i in range(len(x)-m+1)):l=m
  else:h=m
 return l
rr=[]
for k in ['S0118','2298-05']:
 s=works[k]
 rr.append([k,sha(s.encode()),len(norm(s)),longest(s,works['S0121-3']),*[s.count(w)for w in ['刘大安','李敬智','信宜','永平实业','北直隶战局']]])
emit('umikey-other','对照 对照SHA256 归一字数 与第三部最长归一同文 刘大安 李敬智 信宜 永平实业 北直隶战局',rr)
rr=[]
for i,(k,u,d) in enumerate(json.loads((base/'entries.json').read_text())):
 b=(base/'查档'/f'{i}.json').read_bytes();o=json.loads(b)
 assert o['url']=='https://lgqmonline.top/'+u and o['timestamp']==d and not o['archived_snapshots']
 rr.append([k,i,o['url'],d,'未返回快照',sha(b)])
emit('receipts','编号 回执号 查档地址 目标日期 结果 回执SHA256',rr)
rr=[]
for q,z in json.loads((base/'search.json').read_text()):
 assert z==[]
 rr.append([q,0,'GitHub默认分支检索，上限20，未命中'])
emit('search','检索式 返回数 范围',rr)
print('386 作者两帖46件、同题与跨卷原位、七份查档回执核合')
