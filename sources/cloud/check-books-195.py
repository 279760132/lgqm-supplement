"""按未改动的历史稿、续校稿、灰机公开快照复核。"""
from pathlib import Path
import csv,re,sys,hashlib,subprocess,unicodedata
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def join(a):return ''.join(t+'\n'for t in a).encode()
def load(fn):
 with fn.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
fragments={'2834': [(450, 539)], '2530': [(459, 657)]}
def calc(k,raw,north):
 a={i:t for i,t in enumerate(raw.decode('utf-8-sig').splitlines(),1)if t.strip()}
 edits=[];ann=[];ch=[];fig=[];ref=raw
 def patch(i,j,u,v,why):
  t=a[i];assert t[j-1:j-1+len(u)]==u
  s=t[:j-1]+v+t[j-1+len(u):]
  edits.append([k,i,j,u,v,why,sha(t.encode()),sha(s.encode())]);a[i]=s
 def info(i,t):fig.append([k,i,1,len(a[i]),t])
 def pull(ids,title):ann.append((title,ids,join(a.pop(i)for i in ids)))
 if k=='2834':
  starts=[1];names=['铁甲舰']
  info(125,'尾句呼应前段，原帖题名与状态冲突，待核是否尚有下文')
 elif k=='2530':
  starts=[1,251];names=['欧洲同人','李华梅的爱情']
  for i,j,v in [(5,12,'”'),(5,18,'“'),(5,41,'”'),(15,13,'‘'),(15,31,'’'),(17,1,'‘'),(17,7,'’')]:patch(i,j,"'",v,'按相邻问答配对，保留原弯引')
  assert a[55]=='’'
  patch(53,len(a[53])+1,'','’','将独立闭引归至上段末')
  patch(55,1,'’','','闭引已归53行末')
  assert not a.pop(55)
  patch(95,len(a[95])+1,'','’','次段开头的闭引归此段末')
  patch(97,1,'’','','闭引已归95行末')
  j=a[243].index('*')+1
  fig.append([k,243,j,j,'原单星待核'])
  info(249,'原稿逗号结尾，后一行转独立标题，未补字')
  info(119,'发言续至121行')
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
 start,endflag,author={'2834':(477,467,'猫头鹰快艇'),'2530':(472,465,'酒道醇颐')}[k]
 assert any('未完结' in x.text_content() and x.sourceline==endflag for x in p.xpath('.//td|.//p'))
 assert any(author in x.text_content() for x in p.xpath('.//td|.//p'))
 body=[(e.sourceline,e.tag,t.strip())for e in p.xpath('.//p|.//h2|.//h3')if e.sourceline>=start for t in e.text_content().splitlines()if t.strip()]
 assert [''.join(t.split())for i,e,t in body]==[''.join(v.split())for v in raw.decode('utf-8-sig').splitlines() if v.strip()]
 ln=[]
 for x in p.xpath('.//a[@href]'):
  u=re.split('/web/[0-9]{14}/',x.get('href'))[-1].split('&highlight=')[0].split('&extra=')[0]
  if urlsplit(u).hostname=='tieba.baidu.com':ln.append([k,x.sourceline,'贴吧',re.search('/p/([0-9]+)',u).group(1),u])
  if urlsplit(u).hostname=='bbs.northernbbs.com':ln.append([k,x.sourceline,'北朝',re.search('tid=([0-9]+)',u).group(1),u])
  if x.sourceline==460 and k=='2834':assert '（全）' in x.text_content()
 assert len(ln)==(2 if k=='2834'else 1)
 return [[k,i,t,sha(v.encode())]for i,t,v in body],ln
def check(batch,private,src=None,north=Path('beichao')):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-195.csv'):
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
  if expected:assert [list(r.values())for r in load(batch/(key+'-195.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
if __name__=='__main__':
 import json
 d=Path(sys.argv[1])
 rr=load(d/'receipts-195.csv')
 assert len(rr)==2
 for x in rr:
  b=(d/'2834/对照'/(x['页行']+'.json')).read_bytes()
  assert sha(b)==x['SHA256']and json.loads(b)==dict(url=x['入口'],archived_snapshots={})
