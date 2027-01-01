"""按未改动的历史稿、续校稿、灰机公开快照复核。"""
from pathlib import Path
import csv,re,sys,hashlib,subprocess,unicodedata
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def join(a):return ''.join(t+'\n'for t in a).encode()
def load(fn):
 with fn.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
fragments={'2217': [(471, 864)]}
def calc(k,raw,north):
 a={i:t for i,t in enumerate(raw.decode('utf-8-sig').splitlines(),1)if t.strip()}
 edits=[];ann=[];ch=[];fig=[];ref=raw
 def patch(i,j,u,v,why):
  t=a[i];assert t[j-1:j-1+len(u)]==u
  s=t[:j-1]+v+t[j-1+len(u):]
  edits.append([k,i,j,u,v,why,sha(t.encode()),sha(s.encode())]);a[i]=s
 def info(i,t):fig.append([k,i,1,len(a[i]),t])
 def pull(ids,title):ann.append((title,ids,join(a.pop(i)for i in ids)))
 if k=='2217':
  starts=[373,425,469,523,585];names=[a[i]for i in starts]
  assert all(t.startswith('第'+n+'章')for t,n in zip(names,'一二三四五'))
  assert all(a[i]==a[i+294]for i in range(175,350,2))
  assert '作废' in a[355] and '以新版为主' in a[357]
  for j,(i,b)in enumerate(zip([1,41,95,175,229,291],[41,95,175,229,291,351])):
   pull(list(range(i,b,2)),'旧版'+a[i if j else 5])
  pull([351,353,355,357,359],'新版题署及作者改版声明')
  pull([361,363,365,367],'作者大纲')
  pull([369,371],'关于越南史料的说明')
  info(469,'新469至643行与旧175至349行八十八段完全相同。第三至第五章按新版顺序仅选一次')
  for i,t in list(a.items()):
   marks=[x.start()+1 for x in re.finditer('[“”"]',t)]
   assert len(marks)%2==0,(k,i)
   for nth,pos in enumerate(marks):
    u=t[pos-1];v='“”'[nth%2]
    if u!=v:patch(i,pos,u,v,'据本段发言及引语边界校正开闭方向')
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
 start,endflag,author=499,494,'熊皮帽子近卫军'
 assert any('未完结' in x.text_content() and x.sourceline==endflag for x in p.xpath('.//td|.//p'))
 assert any(author in x.text_content() for x in p.xpath('.//td|.//p'))
 body=[(e.sourceline,e.tag,t.strip())for e in p.xpath('.//p|.//h2|.//h3|.//center')if e.sourceline>=start for t in e.text_content().splitlines()if t.strip()]
 expected=[''.join(t.split())for i,e,t in body]
 assert expected==[''.join(v.split())for v in raw.decode('utf-8-sig').splitlines() if v.strip()]
 ln=[]
 for x in p.xpath('.//a[@href]'):
  u=re.split('/web/[0-9]{14}/',x.get('href'))[-1]
  if urlsplit(u).hostname=='tieba.baidu.com':ln.append([k,x.sourceline,'贴吧',re.search('/p/([0-9]+)',u).group(1),u])
 assert len(ln)==6
 return [[k,i,t,sha(v.encode())]for i,t,v in body],ln
def check(batch,private,src=None,north=Path('beichao')):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-206.csv'):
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
  if expected:assert [list(r.values())for r in load(batch/(key+'-206.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
