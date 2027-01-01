"""按未改动的历史稿、续校稿、灰机公开快照复核。"""
from pathlib import Path
import csv,re,sys,hashlib,subprocess,unicodedata
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def join(a):return ''.join(t+'\n'for t in a).encode()
def load(fn):
 with fn.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def calc(k,raw,north):
 a={i:t for i,t in enumerate(raw.decode('utf-8-sig').splitlines(),1)if t.strip()}
 edits=[];ann=[];ch=[];fig=[];ref=raw
 def patch(i,j,u,v,why):
  t=a[i];assert t[j-1:j-1+len(u)]==u
  s=t[:j-1]+v+t[j-1+len(u):]
  edits.append([k,i,j,u,v,why,sha(t.encode()),sha(s.encode())]);a[i]=s
 def info(i,t):fig.append([k,i,1,len(a[i]),t])
 def pull(ids,title):ann.append((title,ids,join(a.pop(i)for i in ids)))
 if k=='2486':
  starts=[1,7,51,85,125];names=['第'+str(n)+'节'for n in range(1,6)]
  assert [a[j]for j in starts]==[str(n)+'.'for n in range(1,6)]
  for i in (47,115,133,135,137):info(i,'保留拉丁字母代称，不补汉字')
  for i in (127,129,145):
   j=a[i].index('"');l=a[i].rindex('"')
   patch(i,j+1,'"','“','对话开引');patch(i,l+1,'"','”','对话闭引')
  patch(115,63,'“','‘','引中引');patch(115,75,'”','’','引中引')
  for i in list(a):
   for j in reversed([m.start()+1 for m in re.finditer('圌',a[i])]):
    patch(i,j,'圌','','据续校去词内间隔字，按旧行从右至左')
  assert a[109].endswith('广西')and a[111].startswith('去。')
  info(109,'与111同一句，合段');info(111,'接109，字词照存')
  edits.append([k,109,len(a[109])+1,'段界','','同句跨段，连接111行',sha((a[109]+'\n'+a[111]).encode()),sha((a[109]+a[111]).encode())])
  a[109]+=a.pop(111)
 elif k=='2350':
  starts=[1,101];names=['南京集会及转赠缘起','与会者回应']
  assert '长诗'in a[19]
  info(19,'保留转赠说明，以下四十行韵文待核改编与引唱范围')
  for i in range(21,100,2):
   info(i,'旧件韵文仅定位，未计入本次选本');a.pop(i)
  ref=join(a.values())
 elif k=='2457':
  starts=[7];names=['文莱开发与井喷']
  pull([1,3,5],'重写及征题说明')
  info(13,'地名、坐标和井号照存')
  for i,n in [(33,3),(45,2)]:
   j=a[i].index('*')+1;assert a[i].count('*')==n
   fig.append([k,i,j,j+n-1,'旧稿与存页均为星号，未补'])
 elif k=='2536':
  starts=[3];names=['会议与追查']
  pull([1],'提纲及更新说明')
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
 start,endflag,author={'2486':(467,448,'zltts1'),'2350':(304,297,'幸运的特别白'),'2457':(456,445,'baoyuzhiwang'),'2536':(455,444,'狂热祭司')}[k]
 assert any('未完结' in x.text_content() and x.sourceline==endflag for x in p.xpath('.//td'))
 assert any(author in x.text_content() for x in p.xpath('.//td'))
 body=[]
 for x in p.xpath('.//h2|.//p'):
  if x.sourceline<start:continue
  for j,v in enumerate(x.text_content().strip().splitlines(),1):
   if v.strip():body.append((x.sourceline,x.tag+'-'+str(j),v.strip()))
 original=[s for s in raw.decode('utf-8-sig').splitlines() if s.strip()]
 assert [''.join(s.split())for i,t,s in body]==[''.join(s.split())for s in original]
 if k=='2350':
  assert len(body)==61 and [x[0]for x in body[10:50]]==list(range(319,359))
  body=body[:10]+body[50:]
 ln=[]
 for x in p.xpath('.//a[@href]'):
  h=x.get('href');m=re.search(r'tieba[.]baidu[.]com/p/([0-9]+)',h)
  if x.sourceline>=start or not m:continue
  u=re.split('/web/[0-9]{14}/',h)[-1];assert urlsplit(u).hostname=='tieba.baidu.com'
  ln.append([k,x.sourceline,'贴吧',m.group(1),u])
 assert len(ln)==(2 if k=='2457'else 1)
 return [[k,i,t,sha(v.encode())]for i,t,v in body],ln
def check(batch,private,src=None,north=Path('beichao')):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-188.csv'):
  k=r['编号'];d=batch/k
  h,=[v for v in load(base/'底稿索引.csv')if v['卷号']==k]
  raw=(base/h['文件']).read_bytes()
  assert sha(raw)==r['旧稿SHA256']==h['SHA256']
  revised,=private.glob('library/*续校/*/'+k+' */02 *.txt')
  assert revised.read_bytes()==(raw.decode().replace('圌','').encode()if k=='2486'else raw)
  ref,ch,ann,ee,ff=calc(k,raw,north);edits.extend(ee);figs.extend(ff)
  assert (d/'00 存本.txt').read_bytes()==ref
  for sub,records in [('分章',ch),('附录',ann)]:
   for j,(_,ids,b)in enumerate(records,1):assert (d/sub/f'{j:03}.txt').read_bytes()==b
  assert (d/'02 整理正文.txt').read_bytes()==b''.join(x[2]for x in ch)
  if src:
   b=(src/('idx'+r['目录序号']+'.tmp')).read_bytes();assert sha(b)==r['响应SHA256']
   for start,end in {'2486':[(443,559)],'2350':[(291,317),(362,378)],'2457':[(439,487)],'2536':[(439,503)]}[k]:
    fragment=b''.join(b.splitlines(keepends=True)[start-1:end])
    assert (d/'对照'/f'{start}-{end}.html').read_bytes()==fragment
   pp,ii=original(k,b,raw);positions.extend(pp);images.extend(ii)
  print(k,len(ch),len(ann),len(ee))
 for key,expected in [('edits',edits),('ranges',figs),('nodes',positions),('links',images)]:
  if expected:assert [list(r.values())for r in load(batch/(key+'-188.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
