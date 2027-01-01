"""按私有原卷、公开定位核回四部历史连载。可另传原页存档目录。"""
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
 if k=='2152':
  starts=[5,21,29,51,59]
  ann.append(('缘起和提纲提示',[1,3],join([a.pop(1),a.pop(3)])))
  for j in (21,23,29,31,35,41,43,45):pairs(j)
  refs=[a[23][125:],a[27]]
  assert refs[0].startswith('https://www.zhihu.com/question/') and refs[1].startswith('http://lgqm.huiji.wiki/wiki/')
  ann.append(('文内参考链接',[23,27],join(refs)))
  a[23]=a[23][:125];del a[27]
  ids=[j for j in a if j>=73]
  fig.append([k,73,31,len(a[73]),'考证材料开引未收，保留原状'])
  ann.append(('越南人口及开发议论',ids,join(a.pop(j)for j in ids)))
  names=[a[j]for j in starts]
  assert a[71]=='待续'
 elif k=='2171':
  starts=[1,5,91,243,313];names=['引语与题署']+[a[j]for j in starts[1:]]
  pairs(1,(59,71))
  fig.append([k,313,1,len(a[313]),'章题后有一幅人物图，原页651行'])
 elif k=='2176':
  starts=[1,7,11,25,47];names=['传记引文']+[a[j]for j in starts[1:]]
 elif k=='2209':
  starts=[5,83,171,255,365,449,527];names=[a[j]for j in starts]
  ann.append(('改地说明和附问',[1,3],join([a.pop(1),a.pop(3)])))
  pairs(97);pairs(213,(125,128));pairs(409)
  patch(105,len(a[105])+1,'','”','答话前收问句')
  for i,j,why in [(35,37,'跨段书信'),(129,131,'段间断词，连读'),(331,331,'军乐题名与叙述，无需引唱')]:
   fig.append([k,i,1,len(a[i]),why+'，至旧'+str(j)+'行'])
 else:raise ValueError(k)
 if k=='2152':
  assert norm(ref.decode())==norm(''.join(a0 for j,a0 in enumerate(raw.decode('utf-8-sig').splitlines(),1)if a0.strip()))
  assert norm(a[23]+refs[0])==norm(raw.decode('utf-8-sig').splitlines()[22])
  assert sum(len(norm(t))for t in a.values())+sum(len(norm(b.decode()))for _,_,b in ann)==len(norm(ref.decode()))
 else: assert norm(ref.decode())==norm(''.join(x[2].decode()for x in ann)+''.join(a.values()))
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
 start={'2152':494,'2171':488,'2176':469,'2209':458}[k]
 body=[(x.sourceline,x.tag,x.text_content().strip())for x in p.xpath('.//h2|.//h3|.//p')if x.sourceline>=start and x.text_content().strip() and x.text_content().strip()!='目录']
 if k=='2176':
  q,=[x for x in p.xpath('.//blockquote')if x.sourceline==469]
  body.insert(0,(469,'blockquote',q.text.strip()))
 if k=='2209':
  body.append((666,'text',next(x.tail.strip()for x in p.xpath('.//p')if x.sourceline==664)))
  body.sort()
 old=[x for x in raw.decode('utf-8-sig').splitlines()if x.strip()]
 assert [norm(x[2])for x in body]==list(map(norm,old)),(k,len(body),len(old))
 assert '未完结' in p.text_content()
 if k=='2171':
  im,=[x for x in p.xpath('.//img')if x.sourceline>=start]
  assert im.sourceline==651 and '钱朵朵' in im.get('alt')
  body.append((651,'img',im.get('src')));body.sort()
 return [[k,i,t,sha(v.encode())]for i,t,v in body],[[k,x.sourceline,x.get('href').split('?')[0].split('/')[-1]]for x in p.xpath('.//a[@href]')if 'tieba.baidu.com/p/' in x.get('href')and x.sourceline<start]
def check(batch,private,src=None):
 base=private/'library/临高启明同人底稿总集'
 edits=[];positions=[];figs=[];images=[]
 for r in load(batch/'witness-177.csv'):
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
  if expected:assert [list(r.values())for r in load(batch/(key+'-177.csv'))]==[list(map(str,x))for x in expected]
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
if __name__=='__main__':
 from difflib import SequenceMatcher
 from urllib.parse import unquote
 batch,private=map(Path,sys.argv[1:3])
 s=(private/'cloud/100/S0860/02 整理正文.txt').read_bytes()
 assert sha(s)=='934de7f0941b9ff2d85b03d179d47a97d7a7a742f1eec6d6610a43b6477b27d1'
 q=(batch/'2152/附录/003.txt').read_text()
 assert unquote((batch/'2152/附录/002.txt').read_text().splitlines()[1]).endswith('/二五期间，拿下越南')
 assert SequenceMatcher(None,norm(s.decode()),norm(q),autojunk=False).find_longest_match().size==4
 print('2152回链与S0860为异文，未混入')
