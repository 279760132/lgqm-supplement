"""按原卷、旧存页和原位置复核两部未完稿。参数为本批目录、私存根目录，可选存页目录。"""
import csv,hashlib,sys,re,unicodedata,json
from pathlib import Path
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
  t=a[i];assert t[j:j+len(u)]==u
  s=t[:j]+v+t[j+len(u):]
  edits.append([k,i,j+1,u,v,why,sha(t.encode()),sha(s.encode())]);a[i]=s
 if k=='2049':
  starts=[i for i,s in a.items()if re.match(r'^\d+[ .]',s)]
  assert [int(re.match(r'\d+',a[i])[0])for i in starts]==list(range(1,17))
  ref=raw
  for i,t in a.items():
   if i==15:
    patch(i,17,'”','“','首引反向')
    patch(i,94,'’’','“','两枚单闭引用作一处开引')
   elif i==571:patch(i,61,'”','','单层对白末尾重闭')
   elif i==679:
    patch(i,24,'“','‘','引中引起')
    patch(i,44,'”','’','引中引止')
   else:
    marks=[(m.start(),m[0])for m in re.finditer('[“”"]',t)]
    assert len(marks)%2==0
    for l,(j,c) in enumerate(marks):
     fixed='“”'[l%2]
     if fixed!=c:patch(i,j,c,fixed,'同段成对，改半角'if c=='"'else'同段成对，起引反向')
  assert all(x.count('“')==x.count('”')and x.count('‘')==x.count('’')for x in a.values())
  assert norm(raw.decode())==norm(''.join(a.values()))
 else:
  assert len(a)==692
  starts=[i for i,x in a.items()if re.match('^(喜与忧|悲与欢|名与利|成与败|特里尼的《临高风情画》)',x)]
  assert len(starts)==30 and starts[16]==835
  assert a[41][297]=='“'and a[41][302]=='”'
  a[41]=a[41][:297]+a[41][303:]
  ref=join(a.values())
  for title,ids in [('题前五段',[1,3,5,7,9]),('防喷器注',[993]),('丹麦王国注',[1191]),('引文出处',[1285]),('两条作者按',[1289,1291])]:
   ann.append((title,ids,join(a.pop(i)for i in ids)))
  for i in [991,1189,1283,1287]:
   for m in reversed(list(re.finditer(r'\*\d*',a[i]))):patch(i,m.start(),m[0],'','星号指后附说明，原注另存')
  for i,t in list(a.items()):
   if t.startswith('〔图注'):
    fig.append([i,'空题另记'if t=='〔图注  〕'else'图注随稿',sha(t.encode())])
    if t=='〔图注  〕':a.pop(i)
  assert len(fig)==36 and len([r for r in fig if r[1]=='图注随稿'])==3
  for i in starts:
   if i==835:ann.append(('特里尼画集题名',[835],join([a.pop(i)])))
 for lo,hi in zip(starts,starts[1:]+[max(a)+1]):
  if lo not in a:continue
  ids=[i for i in a if lo<=i<hi]
  ch.append((a[lo],ids,join(a[i]for i in ids)))
 return ref,ch,ann,edits,fig
def original(k,page,raw):
 from lxml import html
 p=html.fromstring(page.decode()).get_element_by_id('mw-content-text')
 body=[x for x in p.xpath('.//h2|.//h3|.//p|.//li')if x.sourceline>=(477 if k=='2049'else 495)and x.text_content().strip()]
 t=norm(''.join(x.text_content()for x in body))
 old=norm(''.join(x for x in raw.decode('utf-8-sig').splitlines()if not x.startswith('〔图注')))
 assert t==old and len(t)==(39966 if k=='2049'else 80802)
 return [[k,x.sourceline,x.tag,sha(x.text_content().strip().encode())]for x in body],[[i,x.sourceline,x.get('data-file-width',''),x.get('data-file-height',''),sha(x.get('src','').encode())]for i,x in enumerate(p.xpath('.//img'),1)]
def check(batch,private,src=None):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-169.csv'):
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
 for key,expected in [('edits',edits),('captions',figs),('nodes',positions),('images',images)]:
  if expected:assert [list(r.values())for r in load(batch/(key+'-169.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
