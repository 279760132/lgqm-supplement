"""按未改动的历史稿、续校稿、灰机公开快照复核。"""
from pathlib import Path
import csv,re,sys,hashlib,subprocess,unicodedata
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def join(a):return ''.join(t+'\n'for t in a).encode()
def load(fn):
 with fn.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
fragments={'2694': [(460, 615)], '2848': [(439, 471)], '2412': [(443, 820)]}
def calc(k,raw,north):
 a={i:t for i,t in enumerate(raw.decode('utf-8-sig').splitlines(),1)if t.strip()}
 edits=[];ann=[];ch=[];fig=[];ref=raw
 def patch(i,j,u,v,why):
  t=a[i];assert t[j-1:j-1+len(u)]==u
  s=t[:j-1]+v+t[j-1+len(u):]
  edits.append([k,i,j,u,v,why,sha(t.encode()),sha(s.encode())]);a[i]=s
 def info(i,t):fig.append([k,i,1,len(a[i]),t])
 def pull(ids,title):ann.append((title,ids,join(a.pop(i)for i in ids)))
 if k=='2694':
  starts=[11];names=['立春之殇']
  pull([1,3,5,7,9],'作者说明、初稿更正及答疑')
  for i,j,l in [(129,144,147),(141,4,7)]:
   patch(i,j,'“','‘','引中引开');patch(i,l,'”','’','引中引闭')
  for i in (27,33,85):
   j=a[i].index('**')+1;assert a[i].count('*')==2
   fig.append([k,i,j,j+1,'原段双星，存页与两稿同，待核异本'])
 elif k=='2848':
  starts=[1];names=['陆军大学调教记']
  info(5,'叙述训练及曲名，未见引唱正文')
 elif k=='2412':
  starts=[71,105,131,179,203,227,263,305,353,369,391,423,445,471,509]
  names=[a[j] for j in starts]
  assert all(t.startswith('第'+n+'章')for t,n in zip(names,'一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五'.split()))
  pull(list(range(1,58,2)),'报名帖与个人经历')
  pull([59,61,63,65,67,69],'写作说明、设定及报名原址')
  info(263,'正文普通段落实际为第七章题头')
  info(441,'歌曲仅叙述活动及曲名，无引唱正文')
  patch(355,58,'’','‘','词首误用右单引，按62列闭引配对')
  for i in (155,519):
   for m in re.finditer('[*]+',a[i]):
    fig.append([k,i,m.start()+1,m.end(),'车号六星照存'if i==155 else '双星同两稿，未补'])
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
 start,endflag,author={'2694':(474,466,'ft1603586'),'2848':(455,444,'遥想当年少年阉'),'2412':(502,493,'sxtyjj1')}[k]
 assert any('未完结' in x.text_content() and x.sourceline==endflag for x in p.xpath('.//td|.//p'))
 assert any(author in x.text_content() for x in p.xpath('.//td|.//p'))
 body=[(e.sourceline,e.tag,t.strip())for e in p.xpath('.//p|.//h2|.//h3')if e.sourceline>=start for t in e.text_content().splitlines()if t.strip()]
 a=['']+raw.decode('utf-8-sig').splitlines()
 assert [''.join(t.split())for i,e,t in body]==[''.join(v.split())for v in a if v.strip()]
 if k=='2412':
  ts=[(i,e,t)for i,e,t in body if re.match('^第[一二三四五六七八九十]+章',t)]
  assert len(ts)==15 and ts[6][:2]==(656,'p') and sum(e=='h3' for _,e,_ in ts)==14
  assert a[69].endswith('TopicID=3649976')
 ln=[]
 for x in p.xpath('.//a[@href]'):
  u=re.split('/web/[0-9]{14}/',x.get('href'))[-1];host=urlsplit(u).hostname
  if host not in ['tieba.baidu.com','www.sbanzu.com']:continue
  m=re.search('(?:/p/|TopicID=)([0-9]+)',u)
  if m:ln.append([k,x.sourceline,'贴吧' if host=='tieba.baidu.com' else '南朝',m.group(1),u])
 assert len(ln)==(4 if k=='2412'else 1)
 return [[k,i,t,sha(v.encode())]for i,t,v in body],ln
def check(batch,private,src=None,north=Path('beichao')):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-191.csv'):
  k=r['编号'];d=batch/k
  h,=[v for v in load(base/'底稿索引.csv')if v['卷号']==k]
  raw=(base/h['文件']).read_bytes()
  assert sha(raw)==r['旧稿SHA256']==h['SHA256']
  revised,=private.glob('library/*续校/*/'+k+' */02 *.txt')
  if k=='2412':
   a=raw.decode('utf-8-sig').splitlines()
   assert a[67]=='' and 'TopicID=3649976'in a[68] and revised.read_text().splitlines()==a[:67]+a[69:]
  else:assert revised.read_bytes()==raw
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
  if expected:assert [list(r.values())for r in load(batch/(key+'-191.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
