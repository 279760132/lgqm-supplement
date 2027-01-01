"""按私有原卷、公开定位核回两部历史连载。可另传原页存档目录。"""
from pathlib import Path
import csv,sys,re,hashlib,unicodedata,json
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def join(xs):return ''.join(s+'\n'for s in xs).encode()
def load(fn):
 with fn.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def calc(k,raw):
 a={i:x for i,x in enumerate(raw.decode('utf-8-sig').splitlines(),1)if x.strip()}
 edits=[];ann=[];ch=[];fig=[]
 def patch(i,j,u,v,why):
  t=a[i];assert t[j-1:j-1+len(u)]==u
  s=t[:j-1]+v+t[j-1+len(u):]
  edits.append([k,i,j,u,v,why,sha(t.encode()),sha(s.encode())]);a[i]=s
 def pairs(i,inner=(),omit=()):
  marks=[(j,c)for j,c in enumerate(a[i],1)if c in '“”"'and j not in omit]
  m=0
  for j,c in marks:
   if j in inner:fixed='‘’'[inner.index(j)%2]
   else:fixed='“”'[m%2];m+=1
   if fixed!=c:patch(i,j,c,fixed,'引中引' if j in inner else '依同段起止校引')
  assert m%2==0
 ref=raw
 if k=='2147':
  starts=[1];names=['京畿风云现存连载']
  for j in (77,143,181):
   assert a[j].startswith('〔图注')
   fig.append([k,j,1,len(a[j]),'图注保留原位' if j!=143 else '空图注转附录，原图待核'])
  ann.append(('第二图空注原位',[143],join([a.pop(143)])))
  for i,t in a.items():
   for m in reversed(list(re.finditer('圌',t))):patch(i,m.start()+1,'圌','','沿用续校去插字')
  assert len(edits)==18
  pairs(59,(89,95))
  assert '颓然道：公子' in a[415]
  patch(415,a[415].index('颓然道：')+5,'','“','据冒号后称呼和段末闭引补开引')
  for i,t in [(109,'诏书开引至115行闭引'),(279,'曲名与反应'),(369,'表演及曲名'),(371,'人物提及曲名')]:
   fig.append([k,i,1,len(a[i]),t])
 else:
  starts=[1,85,167,245,349,491];names=[a[j]for j in starts]
  assert a[45].startswith('（**') and a[83]=='—'*32
  ann.append(('作者自拟字号说明',[45],join([a.pop(45)])))
  ann.append(('章节间分隔线',[83],join([a.pop(83)])))
  ids=list(range(355,428,2))
  assert all(a[i]==a[i+74] for i in ids[:12])
  ann.append(('第五章前置短版，另作异文',ids,join(a.pop(i)for i in ids)))
  for j in (11,13):patch(j,a[j].index('囗')+1,'囗','口','沿用续校校形近字')
  for j in (175,177,185,187,193,195):pairs(j)
  pairs(197,(109,112,114,117,149,152))
  patch(203,2,'’','‘','引中引开引')
  fig.append([k,45,1,2,'自拟字号说明起首，非叙事缺字'])
 marks=''.join(re.findall('[“”‘’"]',''.join(a.values())))
 assert re.fullmatch('(“(‘’)*”)*',marks) and '*'not in ''.join(a.values())
 for j,(start,title)in enumerate(zip(starts,names)):
  ids=[v for v in a if v>=start and (j+1==len(starts)or v<starts[j+1])]
  ch.append((title,ids,join(a[v]for v in ids)))
 return ref,ch,ann,edits,fig
def original(k,page,raw):
 from lxml import html
 p=html.fromstring(page.decode()).get_element_by_id('mw-content-text')
 start=454 if k=='2147' else 485
 body=[(x.sourceline,x.tag,x.text_content().strip())for x in p.xpath('.//h3|.//p')if x.sourceline>=start and x.text_content().strip()]
 old=[x for x in raw.decode('utf-8-sig').splitlines()if x.strip()and not x.startswith('〔图注')]
 if k=='2202':
  assert [x[2]for x in body[1:3]]==['儒','凤凰行动']and body[1][0]==487
  regular=body[:1]+body[3:]
  u,n=469,'4013254'
 else:
  regular=body[:];u,n=445,'4933651916'
  ims=[x for x in p.xpath('.//img')if x.sourceline>=start]
  assert [x.sourceline for x in ims]==[495,538,559]
  body.extend((x.sourceline,'img',x.get('src'))for x in ims);body.sort()
 assert [''.join(x[2].split())for x in regular]==[''.join(t.split())for t in old]
 assert n in next(x.get('href')for x in p.xpath('.//a[@href]')if x.sourceline==u and n in x.get('href'))
 return [[k,i,t,sha(v.encode())]for i,t,v in body],[[k,u,n]]
def collate(raw):
 a=['']+raw.decode('utf-8-sig').splitlines()
 cases=[]
 for i in range(355,428,2):
  j,k=(i+74,)*2 if i<=377 else (453,489)if i==379 else (i+112,)*2 if i<395 else (507,509) if i==395 else (i+114,)*2
  lhs=a[i];rhs=''.join(a[j:k+1])
  kind='逐字同'if lhs==rhs else '归一同'if norm(lhs)==norm(rhs)else '有异文'
  cases.append([i,j,k,kind,sha(lhs.encode()),sha(rhs.encode())])
 return cases
def check(batch,private,src=None):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-180.csv'):
  k=r['编号'];d=batch/k
  h,=[v for v in load(base/'底稿索引.csv')if v['卷号']==k]
  raw=(base/h['文件']).read_bytes()
  assert sha(raw)==r['旧稿SHA256']==h['SHA256']
  if k=='2202':
   assert [list(x.values())for x in load(batch/'versions5-180.csv')]==[list(map(str,row))for row in collate(raw)]
  ref,ch,ann,ee,ff=calc(k,raw);edits.extend(ee);figs.extend(ff)
  assert (d/'00 存本.txt').read_bytes()==ref
  for sub,records in [('分章',ch),('附录',ann)]:
   for j,(_,ids,b)in enumerate(records,1):assert (d/sub/f'{j:03}.txt').read_bytes()==b
  assert (d/'02 整理正文.txt').read_bytes()==b''.join(x[2]for x in ch)
  if src:
   b=(src/('idx'+r['目录序号']+'.tmp')).read_bytes();assert sha(b)==r['响应SHA256']
   pp,ii=original(k,b,raw);positions.extend(pp);images.extend(ii)
  print(k,len(ch),len(ann),len(ee))
 for key,expected in [('edits',edits),('ranges',figs),('nodes',positions),('origins',images)]:
  if expected:assert [list(r.values())for r in load(batch/(key+'-180.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
if __name__=='__main__':
 batch,priv=map(Path,sys.argv[1:3])
 for r in load(batch/'calls-180.csv'):
  k=r['编号'];line=int(r['选本行']);v='123'if k=='2159'else'122'
  b=(priv/f'cloud/{v}/{k}/02 整理正文.txt').read_bytes()
  assert sha(b)==r['选本SHA256'] and sha(b.splitlines()[line-1])==r['原段SHA256']
  if line==255:assert b.splitlines()[line-1].count(b'*')==4
  if line==325:assert b'XXX'in b.splitlines()[line-1]
