"""按未改动的历史稿、续校稿、灰机公开快照复核。"""
from pathlib import Path
import csv,re,sys,hashlib,subprocess,unicodedata
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def join(a):return ''.join(t+'\n'for t in a).encode()
def load(fn):
 with fn.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
fragments={'2473': [(427, 691), (708, 1006), (1008, 1163)]}
def calc(k,raw,north):
 a={i:t for i,t in enumerate(raw.decode('utf-8-sig').splitlines(),1)if t.strip()}
 edits=[];ann=[];ch=[];fig=[];ref=raw
 def patch(i,j,u,v,why):
  t=a[i];assert t[j-1:j-1+len(u)]==u
  s=t[:j-1]+v+t[j-1+len(u):]
  edits.append([k,i,j,u,v,why,sha(t.encode()),sha(s.encode())]);a[i]=s
 def info(i,t):fig.append([k,i,1,len(a[i]),t])
 def pull(ids,title):ann.append((title,ids,join(a.pop(i)for i in ids)))
 if k=='2473':
  starts=[1,63,271,379,747,939,1101,1219]
  names=['编分一','编分二','编分三','编分四','编分五','编分六','编分七','编分八']
  for i in (409,1215,1217):info(i,'图注照录，原图位置见存页')
  for i in range(449,472,2):
   info(i,'整行引唱，记位未转入');a.pop(i)
  fig.append([k,1037,68,84,'引唱连外引记位，前后叙述保持原文'])
  a[1037]=a[1037][:67]+a[1037][84:]
  info(593,'曲名及叙述')
  ref=join(a.values())
  patch(611,20,'”','','同一句内话语连续，末列已闭')
  patch(1245,87,'”','‘','内引反向');patch(1245,90,'“','’','内引反向')
  patch(1247,1,'“','','第1245行已开，1253行闭，列表前孤立开引')
  assert not a.pop(1247)
  patch(1257,136,'”','“','拟声开引反向');patch(1257,139,'“','”','拟声闭引反向')
  depth=0
  for i,t in a.items():
   for j,c in enumerate(t,1):
    if c=='“':
     if depth==1:patch(i,j,c,'‘','引中引开')
     depth+=1
    elif c=='”':
     if depth==2:patch(i,j,c,'’','引中引闭')
     depth-=1
    assert 0<=depth<=2,(i,j,depth)
  assert not depth
 else:raise ValueError(k)
 for title,lo,hi in zip(names,starts,starts[1:]+[max(a)+1]):
  ids=[j for j in a if lo<=j<hi];b=join(a[j]for j in ids)
  marks=''.join(re.findall('[“”‘’"]',b.decode()))
  assert re.fullmatch('(?:“(?:‘’)*”|‘’)*',marks),(k,title,marks[:60])
  ch.append((title,ids,b))
 return ref,ch,ann,edits,fig
def original(k,page,raw):
 from lxml import html
 from urllib.parse import urlsplit
 p=html.fromstring(page.decode()).get_element_by_id('mw-content-text')
 assert k=='2473'
 assert any('未完结'in x.text_content()and x.sourceline==433 for x in p.xpath('.//td'))
 assert any('czylcm'in x.text_content()for x in p.xpath('.//td'))
 q=[(e.sourceline,e.tag,t.strip())for e in p.xpath('.//p|.//center')if 440<=e.sourceline<=1163 for t in e.text_content().splitlines()if t.strip()]
 T=[(j,t)for j,t in enumerate(raw.decode('utf-8-sig').splitlines(),1)if t.strip()]
 assert len(q)==len(T)==656
 body=[]
 for (i,tag,t),(j,v)in zip(q,T):
  if j in [409,1215,1217]:t='〔图注 '+t+'〕'
  assert ''.join(t.split())==''.join(v.split()),j
  if not (449<=j<=471 or j==1037):body.append((i,tag,t))
 assert [x.sourceline for x in p.xpath('.//img') if x.sourceline>=440]==[672,1100,1101]
 u='http://tieba.baidu.com/p/4781971021'
 assert any(x.sourceline==433 and x.get('href').endswith(u)for x in p.xpath('.//a[@href]'))
 ln=[[k,433,'贴吧','4781971021',u]]
 return [[k,i,t,sha(v.encode())]for i,t,v in body],ln
def check(batch,private,src=None,north=Path('beichao')):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-192.csv'):
  k=r['编号'];d=batch/k
  h,=[v for v in load(base/'底稿索引.csv')if v['卷号']==k]
  raw=(base/h['文件']).read_bytes()
  assert sha(raw)==r['旧稿SHA256']==h['SHA256']
  revised,=private.glob('library/*续校/*/'+k+' */02 *.txt')
  assert revised.read_bytes()==raw
  ref,ch,ann,ee,ff=calc(k,raw,north);edits.extend(ee);figs.extend(ff)
  assert (d/'00 存本.txt').read_bytes()==ref
  for sub,records in [('分章',ch),('附录',ann)]:
   for j,(_,ids,b)in enumerate(records,1):assert (d/sub/f'{j:03}.txt').read_bytes()==b
  assert (d/'02 整理正文.txt').read_bytes()==b''.join(x[2]for x in ch)
  if src:
   b=(src/('idx'+r['目录序号']+'.tmp')).read_bytes();assert sha(b)==r['响应SHA256']
   for start,end in fragments[k]:
    fragment=b''.join(b.splitlines(keepends=True)[start-1:end])
    assert (d/'对照'/f'{start}-{end}.html').read_bytes()==fragment
   pp,ii=original(k,b,raw);positions.extend(pp);images.extend(ii)
  print(k,len(ch),len(ann),len(ee))
 for key,expected in [('edits',edits),('ranges',figs),('nodes',positions),('links',images)]:
  if expected:assert [list(r.values())for r in load(batch/(key+'-192.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
