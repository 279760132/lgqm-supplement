"""按未改动的历史稿、续校稿、灰机公开快照复核。"""
from pathlib import Path
import csv,re,sys,hashlib,subprocess,unicodedata
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def join(a):return ''.join(t+'\n'for t in a).encode()
def load(fn):
 with fn.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
fragments={'2252': [(436, 948)], '2268': [(436, 543), (565, 731)], '2458': [(436, 1213)]}
def calc(k,raw,north):
 a={i:t for i,t in enumerate(raw.decode('utf-8-sig').splitlines(),1)if t.strip()}
 edits=[];ann=[];ch=[];fig=[];ref=raw
 def patch(i,j,u,v,why):
  t=a[i];assert t[j-1:j-1+len(u)]==u
  s=t[:j-1]+v+t[j-1+len(u):]
  edits.append([k,i,j,u,v,why,sha(t.encode()),sha(s.encode())]);a[i]=s
 def info(i,t):fig.append([k,i,1,len(a[i]),t])
 def pull(ids,title):ann.append((title,ids,join(a.pop(i)for i in ids)))
 if k=='2252':
  starts=[3];names=['常师德']
  pull([1],'作者自述续篇关系')
  for i,j,l in [(211,51,56),(675,6,9),(677,13,16)]:
   patch(i,j,'“','‘','引中引开');patch(i,l,'”','’','引中引闭')
  patch(335,24,'”','“','报纸摘语校开引')
  patch(371,60,'','“','据接着说后的冒号与原闭引补开引')
  patch(551,19,'','”','说话转尼克的叙述前补闭引')
  info(209,'报告引语续至211行，保留跨段结构')
  info(525,'提及木器样图属情节，不是网页图片占位')
 elif k=='2268':
  assert a[299]==a[343] and a[299].strip().startswith('奥尔朗元帅')
  starts=[1];names=['商丘之战——伏波军神话的破灭']
  info(143,'存页544至564行有二十一段引唱。两份历史稿只存起唱叙述及接续动作，保留现有范围，单列原位')
  for i,t in a.items():
   for m in re.finditer('哔',t):
    fig.append([k,i,m.start()+1,m.end(),'异署续写的代字照留，未作补写'])
  pull(list(range(299,343,2)),'奥尔朗元帅续写一')
  pull(list(range(343,402,2)),'奥尔朗元帅续写二')
 elif k=='2458':
  starts=[7,137,833,915,1273];names=[a[i]for i in starts]
  assert names==['经远号','生活','经远号6','舰内','芳草地的宿舍']
  pull([1,3,5],'作者说明与前稿题名')
  for i in [165,501,511,1231]:
   j=a[i].index('*')+1;assert a[i].count('*')==2
   fig.append([k,i,j,j+1,'同位双星，待查未遮原帖'])
  patch(99,54,'’','','引语已闭，去尾部孤立单引')
  patch(171,44,'”','','说话已闭，去叙述后多余闭引')
  patch(301,39,'“','‘','引中引开');patch(301,44,'”','’','引中引闭')
  patch(1023,10,'”','','重复闭引留一')
  patch(1207,1,'','“','据问答及句末闭引补开引')
  patch(1313,74,'’','‘','内层开引校方向')
  info(39,'与41行同一距离口令，原位重复两次保留')
  info(127,'对话内长串符号含一枚左单引，照存，不作内层引语解析，待核原发')
  info(519,'航海日志在情节中，留原位')
  info(765,'大合唱比喻炮火，未引唱')
  info(833,'经远号6为独立行，无连续章号，按场景分件不补编号')
 else:raise ValueError(k)
 for title,lo,hi in zip(names,starts,starts[1:]+[max(a)+1]):
  ids=[j for j in a if lo<=j<hi];b=join(a[j]for j in ids)
  marks=''.join(re.findall('[“”‘’"]',b.decode()))
  if k=='2458' and 127 in ids:
   assert a[127][17]=='‘' and a[127].count('‘')==1
   marks=''.join(re.findall('[“”‘’"]',join(a[i][:17]+a[i][18:] if i==127 else a[i] for i in ids).decode()))
  assert re.fullmatch('(?:“(?:‘’)*”|‘’)*',marks),(k,title,marks[:60])
  ch.append((title,ids,b))
 return ref,ch,ann,edits,fig
def original(k,page,raw):
 from lxml import html
 from urllib.parse import urlsplit
 p=html.fromstring(page.decode()).get_element_by_id('mw-content-text')
 start,endflag,author={'2252':(455,443,''),'2268':(455,445,'棘背龙大帝'),'2458':(457,444,'彼得小帝')}[k]
 assert any('未完结' in x.text_content() and x.sourceline==endflag for x in p.xpath('.//td|.//p'))
 if author:assert any(author in x.text_content() for x in p.xpath('.//td|.//p'))
 body=[(e.sourceline,e.tag,t.strip())for e in p.xpath('.//p|.//h2|.//h3|.//center')if e.sourceline>=start for t in e.text_content().splitlines()if t.strip()]
 if k=='2268':
  assert [i for i,e,t in body if 544<=i<=564]==list(range(544,565))
  body=[(i,e,t)for i,e,t in body if not 544<=i<=564]
 expected=[''.join(t.split())for i,e,t in body]
 assert expected==[''.join(v.split())for v in raw.decode('utf-8-sig').splitlines() if v.strip()]
 ln=[]
 for x in p.xpath('.//a[@href]'):
  u=re.split('/web/[0-9]{14}/',x.get('href'))[-1]
  if urlsplit(u).hostname=='tieba.baidu.com':ln.append([k,x.sourceline,'贴吧',re.search('/p/([0-9]+)',u).group(1),u])
 assert len(ln)==1
 return [[k,i,t,sha(v.encode())]for i,t,v in body],ln
def check(batch,private,src=None,north=Path('beichao')):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-208.csv'):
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
  if expected:assert [list(r.values())for r in load(batch/(key+'-208.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
