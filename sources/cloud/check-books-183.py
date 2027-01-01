"""按未改动的历史稿、续校稿、北朝存档与灰机公开快照复核。"""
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
 def inner(i,j,l):
  patch(i,j,'“','‘','引中引');patch(i,l,'”','’','引中引')
 if k=='2239':
  info(133,'登船叙述和曲名保留，后接引唱区')
  for j in (135,137,139):info(j,'引唱区仅定位，原件不动');a.pop(j)
  ref=join(a.values())
  inner(23,105,108)
  patch(159,17,'','”','据同段问答次序补闭引')
  starts=[1,37,119,141];names=['原发7947689','原发7950048','原发7960976','原发7960981']
  t=['']+subprocess.check_output(['git','-C',north,'show','d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa:content/beichao/629941.md']).decode().splitlines()
  for j,title in [(112,'部分改编说明'),(270,'转正及写作情况')]:ann.append((title,[j],join([t[j]])))
 elif k=='2436':
  starts=[1,9,19,25,33,39,49];names=[a[j]for j in starts]
  pull([17],'场所称谓变更说明')
  for j in [31,37,47,57]:info(j,'原待续标志，末件待续')
 elif k=='2856':
  starts=[1,17,41,55,67,81,93];names=[a[j]for j in starts]
  pull([15,53,65,79],"作者更新预告")
  patch(73,236,'“','','同一人物连续答话，去句间多余开引')
 elif k=='2429':
  starts=[1,15,65,127,161];names=['篇首会议']+[a[j]for j in starts[1:]]
  inner(7,37,49);info(7,'人物转述遗言，不作演唱')
  patch(97,45,'','”','燃料问句末与答句分开')
  patch(107,160,'’','”','直接解释至俗称止');patch(107,149,'‘','“','解释另起发言')
  patch(203,47,'','“','说话提示冒号后补开引')
 elif k=='2900':
  starts=[5,31,65,111];names=[a[j]for j in starts]
  pull([1,3],'作者说明、参考和致谢')
  pull([29,109],'作者分节和续更说明')
  info(167,'存页段落标签之外的末句，照收')
 elif k=='2819':
  starts=[3,57,175,301,359,471];names=[a[j]for j in starts]
  pull([1],'作者写作缘起')
  inner(35,29,37)
  for j in (369,375):info(j,'遮字仍待核，照存原符号')
  info(479,'引唱前的叙述，存页904至920行引唱另核')
  patch(473,202,'','“','三项并列，第一项补开引')
  for j,l in [(485,6),(495,56)]:patch(j,l,'囗','口','据既有续校形近字')
  patch(535,27,'','”','呼喊至叹号后闭引')
  for j in [537,539,541]:
   patch(j,1,'”','“','问答段首校开引');patch(j,len(a[j]),'“','”','问答段末校闭引')
  patch(543,a[543].index('问道')+3,'','“','问话提示后开引')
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
 start,endflag={'2239':(506,495),'2436':(477,449),'2856':(496,487),'2429':(490,472),'2900':(504,496),'2819':(473,449)}[k]
 assert any('未完结' in x.text_content() and x.sourceline==endflag for x in p.xpath('.//p|.//td'))
 body=[(x.sourceline,x.tag,x.text_content().strip())for x in p.xpath('.//h2|.//h3|.//p|.//center')if x.sourceline>=start and not(k=='2239'and 583<=x.sourceline<=611 or k=='2819'and 904<=x.sourceline<=920)and x.text_content().strip()]
 if k=='2900':
  t=next(x.tail.strip() for x in p.xpath('.//p')if x.sourceline==590)
  assert t==page.decode().splitlines()[591].split('</div>')[0]
  body.append((592,'text',t))
 original=[s for i,s in enumerate(raw.decode('utf-8-sig').splitlines(),1)if s.strip()and not(k=='2239'and 135<=i<=139)]
 assert [''.join(s.split())for i,t,s in body]==[''.join(s.split())for s in original]
 ln=[]
 for x in p.xpath('.//a[@href]'):
  h=x.get('href');m=re.search(r'(?:tid=|/p/|thread-)(\d{4,})',h)
  if x.sourceline>=start or not m:continue
  u=re.split('/web/[0-9]{14}/',h)[-1];host=urlsplit(u).hostname
  assert host and re.fullmatch(r'(?:bbs\.north(?:ernbbs|dy)\.(?:com|cn)|tieba\.baidu\.com|zhuanlan\.zhihu\.com)',host),host
  if k=="2856" and "northernbbs" in host:u=u.split("&",2)[0]+"&tid="+m.group(1)
  ln.append([k,x.sourceline,'贴吧'if 'baidu' in host else '知乎'if 'zhihu'in host else '北朝',m.group(1),u])
 return [[k,i,t,sha(v.encode())]for i,t,v in body],ln
def check(batch,private,src=None,north=Path('beichao')):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-183.csv'):
  k=r['编号'];d=batch/k
  h,=[v for v in load(base/'底稿索引.csv')if v['卷号']==k]
  raw=(base/h['文件']).read_bytes()
  assert sha(raw)==r['旧稿SHA256']==h['SHA256']
  revised,=private.glob('library/*续校/*/'+k+' */02 *.txt')
  assert revised.read_bytes()==(raw.decode().replace('囗','口').encode()if k=='2819'else raw)
  ref,ch,ann,ee,ff=calc(k,raw,north);edits.extend(ee);figs.extend(ff)
  assert (d/'00 存本.txt').read_bytes()==ref
  for sub,records in [('分章',ch),('附录',ann)]:
   for j,(_,ids,b)in enumerate(records,1):assert (d/sub/f'{j:03}.txt').read_bytes()==b
  assert (d/'02 整理正文.txt').read_bytes()==b''.join(x[2]for x in ch)
  if src:
   b=(src/('idx'+r['目录序号']+'.tmp')).read_bytes();assert sha(b)==r['响应SHA256']
   pp,ii=original(k,b,raw);positions.extend(pp);images.extend(ii)
  print(k,len(ch),len(ann),len(ee))
 for key,expected in [('edits',edits),('ranges',figs),('nodes',positions),('origins',images)]:
  if expected:assert [list(r.values())for r in load(batch/(key+'-183.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
