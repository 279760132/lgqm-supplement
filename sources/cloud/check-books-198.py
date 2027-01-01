"""按未改动的历史稿、续校稿、灰机公开快照复核。"""
from pathlib import Path
import csv,re,sys,hashlib,subprocess,unicodedata
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def join(a):return ''.join(t+'\n'for t in a).encode()
def load(fn):
 with fn.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
fragments={'2773': [(451, 498)], '2748': [(439, 525)], '2432': [(450, 500)], '2582': [(463, 527)]}
def calc(k,raw,north):
 a={i:t for i,t in enumerate(raw.decode('utf-8-sig').splitlines(),1)if t.strip()}
 edits=[];ann=[];ch=[];fig=[];ref=raw
 def patch(i,j,u,v,why):
  t=a[i];assert t[j-1:j-1+len(u)]==u
  s=t[:j-1]+v+t[j-1+len(u):]
  edits.append([k,i,j,u,v,why,sha(t.encode()),sha(s.encode())]);a[i]=s
 def info(i,t):fig.append([k,i,1,len(a[i]),t])
 def pull(ids,title):ann.append((title,ids,join(a.pop(i)for i in ids)))
 if k=='2773':
  starts=[1];names=['蓬莱-1631演习']
  info(1,'吊车图注原位保留，图片待核')
  info(43,'原页标转正、未完，文末另有待续标记')
 elif k=='2748':
  starts=[3];names=['航母舰队穿越临高']
  pull([1],'开篇致读者')
  assert all(a[j]==a[j+10] for j in (79,81,85,87)) and a[83]==a[93]+'。'
  pull([89,91,93,95,97],'明秋与陈晓浩相认，重复五段另存')
  info(79,'旧79至87行对应89至97行，首组83行句号完整，取首组，次组另存')
  info(3,'第3至7行是穿越背景，随叙事保留')
  for i in (35,39,51,69,71,75,77):
   marks=[m.start()+1 for m in re.finditer('"',a[i])]
   assert len(marks)==(4 if i==35 else 2)
   for h,j in enumerate(marks):patch(i,j,'"','“”'[h%2],'依同段直引次序成对排印')
  assert a[107][37:39]=='**'
  fig.append([k,107,38,39,'两稿和原页同为双星，未补'])
 elif k=='2432':
  starts=[1];names=['扬帆太平洋']
  info(49,'末句后同段待续标记，保留')
 elif k=='2582':
  starts=[1];names=[a[1]]
  info(63,'唱喏为行礼动作')
  j=a[75].index('能能')+2
  patch(75,j,'能','','回末能否问句中能连排两次，校去第二个，原稿照存')
  info(75,'回末预告下回，未另编第二回')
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
 start,endflag,author={'2773':(477,467,'bushi'),'2748':(455,444,'扎姆'),'2432':(476,466,'ft1603586'),'2582':(483,469,'萧尒')}[k]
 assert any('未完结' in x.text_content() and x.sourceline==endflag for x in p.xpath('.//td|.//p'))
 assert any(author in x.text_content() for x in p.xpath('.//td|.//p'))
 body=[(e.sourceline,e.tag,t.strip())for e in p.xpath('.//p|.//h2|.//h3|.//center')if e.sourceline>=start for t in e.text_content().splitlines()if t.strip()]
 expected=[''.join(t.split())for i,e,t in body]
 if k=='2773':
  assert body[0][:2]==(477,'center') and any(x.sourceline==477 for x in p.xpath('.//img')) and any('已转正'in x.text_content() for x in p.xpath('.//p'))
  expected[0]='〔图注'+expected[0]+'〕'
 assert expected==[''.join(v.split())for v in raw.decode('utf-8-sig').splitlines() if v.strip()]
 ln=[]
 for x in p.xpath('.//a[@href]'):
  u=re.split('/web/[0-9]{14}/',x.get('href'))[-1]
  dest={'tieba.baidu.com':'贴吧','bbs.northernbbs.com':'北朝','zhuanlan.zhihu.com':'知乎专栏'}.get(urlsplit(u).hostname)
  if dest:ln.append([k,x.sourceline,dest,re.search('(?:/p/|tid=)([0-9]+)',u).group(1),u])
 assert len(ln)==1
 return [[k,i,t,sha(v.encode())]for i,t,v in body],ln
def check(batch,private,src=None,north=Path('beichao')):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-198.csv'):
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
  if expected:assert [list(r.values())for r in load(batch/(key+'-198.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
