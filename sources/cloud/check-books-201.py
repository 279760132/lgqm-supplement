"""按未改动的历史稿、续校稿、灰机公开快照复核。"""
from pathlib import Path
import csv,re,sys,hashlib,subprocess,unicodedata
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def join(a):return ''.join(t+'\n'for t in a).encode()
def load(fn):
 with fn.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
fragments={'2614': [(483, 684)], '2426': [(439, 534)], '2780': [(440, 552)], '2269': [(443, 615)], '2831': [(459, 491), (493, 493), (514, 514)]}
def calc(k,raw,north):
 a={i:t for i,t in enumerate(raw.decode('utf-8-sig').splitlines(),1)if t.strip()}
 edits=[];ann=[];ch=[];fig=[];ref=raw
 def patch(i,j,u,v,why):
  t=a[i];assert t[j-1:j-1+len(u)]==u
  s=t[:j-1]+v+t[j-1+len(u):]
  edits.append([k,i,j,u,v,why,sha(t.encode()),sha(s.encode())]);a[i]=s
 def info(i,t):fig.append([k,i,1,len(a[i]),t])
 def pull(ids,title):ann.append((title,ids,join(a.pop(i)for i in ids)))
 if k=='2614':
  starts=[1,37,107,149,177,205,231,255];names=[a[i]for i in starts]
  assert names==['第'+i+'章'for i in '一二三四五六七八']
  assert all(a[i]==a[i+42]for i in range(67,106,2))
  pull(list(range(67,106,2)),'第二章末与第三章同文的二十段')
  info(107,'旧67至105行二十段与109至147行完全相同。取有第三章题头的一组，旧组留附录')
  for i in (19,21):
   j=a[i].index('*')+1
   assert a[i][j-2:j+3]=='党*国*生'
   fig.append([k,i,j,j+2,'两次同名两星同位，留待作者原发复核'])
  patch(189,1,'”','','上段递烟话语已收束，此处为叙述，去孤立闭引')
  patch(203,len(a[203])+1,'','”','章末警句补闭引，属编辑判断')
  patch(227,58,'”','','命令后有连续空引号，留开引接命令内容')
  assert a[289].endswith('后脚') and a[291].startswith('跟一碰')
  info(289,'旧289和291行在后脚跟一词中间换行，接排为一段')
  patch(289,len(a[289])+1,'',a.pop(291),'据第291行接排跨行断词')
 elif k=='2426':
  starts=[1];names=['战争！大明琼岛群穿战纪']
  for i,j in [(79,41),(99,40),(107,11),(115,25)]:
   patch(i,j,'','“','连续发令或喊话在两句之间缺一侧引号，按句界成对排印')
  info(119,'末句问话为惯用语，未引唱')
 elif k=='2780':
  starts=[5];names=['蟾蜍骑士，向草原进军']
  pull([1,3],'更新致谢及与征途同系列的说明')
  info(23,'对话中唱这出为习语')
 elif k=='2269':
  starts=[13,121,149];names=[a[i]for i in starts]
  pull(list(range(1,12,2)),'开篇致读者')
  pull(list(range(109,120,2)),'征询意见及人物性格说明')
  info(59,'只写队伍的歌声与口号，不含唱词')
  info(151,'第三章卷首叙事引语及153行陆有禄回忆录署题一并保留')
 elif k=='2831':
  starts=[1];names=['钢铁战士扶波军']
  info(35,'存页492行引唱部分不在项目历史稿，按原有叙述与37行衔接，另记图文位置')
  info(39,'存页495至510行另有两处引唱与曲调标记，仅记位置。末行操练口令照原稿')
 else:raise ValueError(k)
 for i,t in list(a.items()):
  marks=[x.start()+1 for x in re.finditer('[“”"\x27]',t)]
  assert len(marks)%2==0,(k,i)
  for nth,pos in enumerate(marks):
   u=t[pos-1];v='“”'[nth%2]
   if u!=v:patch(i,pos,u,v,'按本段说话及引语边界校正开闭方向')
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
 start,endflag,author={'2614':(515,506,'高级西点'),'2426':(455,445,'高级西点'),'2780':(457,446,'奥尔朗元帅'),'2269':(470,450,'太府寺卿蓝'),'2831':(474,465,'高级西点')}[k]
 assert any('未完结' in x.text_content() and x.sourceline==endflag for x in p.xpath('.//td|.//p'))
 assert any(author in x.text_content() for x in p.xpath('.//td|.//p'))
 body=[(e.sourceline,e.tag,t.strip())for e in p.xpath('.//p|.//h2|.//h3|.//center')if e.sourceline>=start for t in e.text_content().splitlines()if t.strip()]
 if k=='2831':
  assert [i for i,e,t in body if 495<=i<=510]==[495,500,504,510]
  body=[(i,e,t.rsplit('”',1)[-1] if i==492 else t)for i,e,t in body if not 495<=i<=510]
 expected=[''.join(t.split())for i,e,t in body]
 assert expected==[''.join(v.split())for v in raw.decode('utf-8-sig').splitlines() if v.strip()]
 ln=[]
 for x in p.xpath('.//a[@href]'):
  u=re.split('/web/[0-9]{14}/',x.get('href'))[-1]
  if urlsplit(u).hostname=='tieba.baidu.com':ln.append([k,x.sourceline,'贴吧',re.search('/p/([0-9]+)',u).group(1),u])
 assert len(ln)==(8 if k=='2614' else 1)
 return [[k,i,t,sha(v.encode())]for i,t,v in body],ln
def check(batch,private,src=None,north=Path('beichao')):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-201.csv'):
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
  if expected:assert [list(r.values())for r in load(batch/(key+'-201.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
