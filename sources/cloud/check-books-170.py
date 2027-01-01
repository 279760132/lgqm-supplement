"""按私有原卷、公开定位核回四部历史连载。可另传原页存档目录。"""
from pathlib import Path
import csv,sys,re,hashlib,unicodedata,json
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def join(xs):return ''.join(s+'\n'for s in xs).encode()
def load(fn):
 with fn.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
hr=[3,5,11,13,19,21,35,37,45,51,57,63,75,93,113,125,143,171,185,195,211,221,243]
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
 if k=='2045':
  starts=[5,37,93,113];names=[a[i] for i in [7,37,93,113]]
  ann.append(('作者说明与更新说明',[1,3],join([a.pop(1),a.pop(3)])))
  pairs(21,omit=(274,))
  patch(21,274,'"','“','古籍引文半角开引')
  patch(21,298,'','”','暂按引后首个句号收引，编辑判断待核')
  patch(59,17,'“','”','上承53行')
  patch(61,4,'”','“','下接63至69行')
  patch(73,76,'”','','同一话轮中间多闭引')
  pairs(73)
  patch(79,64,'','”','问句后转叙述')
  pairs(109,(53,57));pairs(123,(347,351));pairs(127,(26,43))
  pairs(129);patch(131,251,'“','','同一句内多开引');pairs(131)
  pairs(133,(148,151,152,155,157,160,161,164,165,168,170,173));pairs(135,(58,63))
 elif k=='2068':
  starts=[1,49,95];names=[a[i]for i in starts]
  patch(17,23,'','”','转叙述前收引')
  for i in (17,25,53,91):pairs(i)
  patch(129,125,'','”','右括号前收引')
 elif k=='2073':
  starts=[1]+hr;names=[f'原页分隔 {i:02}'for i in range(1,len(starts)+1)]
  patch(49,len(a[49])+1,'','”','段末收引，次段另起叙事')
  patch(267,30,'“','','句尾与269行段首重开')
  patch(293,33,'”','','叙事中多闭引，前段已收')
 else:
  assert k=='2076'
  starts=[1];names=['丛林战']
  for u,v in [(155,213),(126,138)]:
   assert a[79][u-1]=='“'and a[79][v-1]=='”'
   fig.append([k,79,u,v,'引唱仅留位置，回查原卷'])
   a[79]=a[79][:u-1]+a[79][v:]
  ref=join(a.values());patch(69,119,'”','“','拟声开引');patch(69,121,'“','”','拟声收引')
 assert norm(ref.decode())==norm(''.join(x[2].decode()for x in ann)+''.join(a.values()))
 assert list(a)[0]==starts[0]
 for title,lo,hi in zip(names,starts,starts[1:]+[max(a)+1]):
  ids=[i for i in a if lo<=i<hi]
  t=join(a[i]for i in ids)
  for u,v in [('“','”'),('‘','’')]:assert t.decode().count(u)==t.decode().count(v),(lo,u,v)
  ch.append((title,ids,t))
 return ref,ch,ann,edits,fig
def original(k,page,raw):
 from lxml import html
 p=html.fromstring(page.decode()).get_element_by_id('mw-content-text')
 start={'2045':472,'2068':467,'2073':455,'2076':454}[k]
 body=[x for x in p.xpath('.//h2|.//h3|.//p')if x.sourceline>=start and x.text_content().strip()]
 old=[x for x in raw.decode('utf-8-sig').splitlines()if x.strip()]
 assert [norm(x.text_content())for x in body]==list(map(norm,old))
 assert '未完结' in p.text_content()
 if k=='2073':assert [1+2*sum(y.sourceline<x.sourceline for y in body)for x in p.xpath('.//hr')if x.sourceline>=start]==hr
 return [[k,x.sourceline,x.tag,sha(x.text_content().strip().encode())]for x in body],[[k,x.sourceline,x.get('href').split('/http://')[-1].split('?')[0].split('/')[-1]]for x in p.xpath('.//a[@href]')if 'tieba.baidu.com/p/' in x.get('href')and x.sourceline<start]
def check(batch,private,src=None):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-170.csv'):
  k=r['编号'];d=batch/k
  h,=[v for v in load(base/'底稿索引.csv')if v['卷号']==k]
  raw=(base/h['文件']).read_bytes()
  assert sha(raw)==r['旧稿SHA256']==h['SHA256']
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
  if expected:assert [list(r.values())for r in load(batch/(key+'-170.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
