"""按私有原卷、公开定位核回四部历史连载。可另传原页存档目录。"""
from pathlib import Path
import csv,sys,re,hashlib,unicodedata,json
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def join(xs):return ''.join(s+'\n'for s in xs).encode()
def load(fn):
 with fn.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
hr=[15,37,67,75,99,127,137,145,161,191,203,249,271,291,307,325,363,395,423,463,499,511,537,551,575,607,641,665,703,733,753,781]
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
 if k=='2382':
  starts=[3];names=['广西征伐']
  ann.append(('作者写作说明',[1],join([a.pop(1)])))
  patch(53,190,'','“','点头后重开问句')
 elif k=='2085':
  for i in [677,693,725]:
   assert a[i].startswith('“') and a[i].endswith('”')
   fig.append([k,i,1,len(a[i]),'引唱位置，原卷保留'])
   a.pop(i)
  ref=join(a.values())
  starts=[7]+hr;names=[f'原页分隔 {i:02}'for i in range(1,len(starts)+1)]
  ann.append(('作者世界观声明及转入正文提示',[1,3,5],join([a.pop(i)for i in [1,3,5]])))
 elif k=='2104':
  starts=[1,193,253,361,489,713,1075,1197];names=[a[i]for i in starts]
  patch(91,99,'”','','去词内误置引号，移到位置二字之前')
  patch(91,98,'','“','位置二字之前开引')
  for i in (9,11,85,91,109,135,341,459,577,621,1085,1087,1153,1169,1177):pairs(i)
  patch(1247,122,'’','','双引后无对应开引')
 elif k=='2126':
  starts=[1];names=['临高穿越一日游']
  patch(5,34,'”','‘','牌名内开引')
  patch(5,39,'','’','牌名四字收引')
  for i in (7,9,13,17,61,63,75,77,103,105,107,109,177,207,209):pairs(i)
 else:raise ValueError(k)
 for j,t in a.items():
  if t.startswith('〔图注') or re.search('[＊*■□�]',t):
   fig.append([k,j,1,len(t),'保留图注'if t.startswith('〔图注')else '疑符待校'])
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
 start={'2382':456,'2085':473,'2104':472,'2126':455}[k]
 body=[x for x in p.xpath('.//h2|.//h3|.//p|.//img|.//center')if x.sourceline>=start and (x.tag=='img' or (x.text_content().strip()and (x.tag!='center' or x.sourceline==956 and k=='2104')))]
 old=[x for x in raw.decode('utf-8-sig').splitlines()if x.strip()]
 linked=[x for x in body if not (k=='2104' and x.sourceline==546 and x.tag=='img')]
 assert len(linked)==len(old),(k,len(linked),len(old))
 for idx,(x,t)in enumerate(zip(linked,old)):
  if x.tag=='img':
   title=x.getparent().getparent().text_content().strip() if x.sourceline!=779 else x.get('alt','')
   assert t.startswith('〔图注')and norm(title)==norm(t[3:-1]),(k,idx,x.sourceline)
  else:assert norm(x.text_content())==norm(t),(k,idx,x.sourceline)
 assert '未完结' in p.text_content()
 if k=='2085':assert [1+2*sum(y.sourceline<x.sourceline for y in body)for x in p.xpath('.//hr')if x.sourceline>=start]==hr
 return [[k,x.sourceline,x.tag,sha((x.get("src") if x.tag=="img" else x.text_content().strip()).encode())]for x in body],[[k,x.sourceline,x.get('href').split('/http://')[-1].split('?')[0].split('/')[-1]]for x in p.xpath('.//a[@href]')if 'tieba.baidu.com/p/' in x.get('href')and x.sourceline<start]
def check(batch,private,src=None):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-175.csv'):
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
  if expected:assert [list(r.values())for r in load(batch/(key+'-175.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
if __name__=='__main__':
 batch=Path(sys.argv[1])
 rows=load(batch/'figures-175.csv')
 for k,n in [('2382',7),('2104',18)]:
  a=load(batch/k/'图像来源.csv')
  b=[x for x in rows if x['编号']==k]
  assert len(a)==len(b)==n
  for f,p in zip(a,b):
   assert f['原页行']==p['原页行'] and sha(f['图像存档指向'].encode())==p['图像地址SHA256']
   assert any(x['编号']==k and x['页行']==p['原页行'] and x['段落SHA256']==p['图像地址SHA256']for x in load(batch/'nodes-175.csv'))
