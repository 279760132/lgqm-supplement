"""参数依次为私库、补遗库和只读原库。核续校稿与两份原发存档。"""
from pathlib import Path
import hashlib,csv,json,sys,re,unicodedata,subprocess
if not __debug__:raise SystemExit('请启用断言')
V,P,O=map(Path,sys.argv[1:4]);root=Path(__file__).resolve().parent
export='--build'in sys.argv
d=root/'2523' if export else V/'cloud/253/2523'
wiki='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
url='https://github.com/lzjluzijie/lgqm/blob/'+wiki+'/data/wikitext/枪杆子里面出政权.txt'
north='https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/760983.md'
def sha(b):return hashlib.sha256(b).hexdigest()
def n(b):return len(''.join(b.decode().split()))
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def store(f,b):
 if export:f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 else:assert f.read_bytes()==b
def table(f,a):
 if export:
  with f.open('w',encoding='utf-8-sig',newline='')as g:csv.writer(g,lineterminator='\n').writerows(a)
 else:assert list(csv.reader(f.open(encoding='utf-8-sig')))==[[str(c)for c in r]for r in a]
r,=(V/'library').glob('*续校/未完或缺文/2523 *')
orig=(r/'02 正文.txt').read_bytes();alt=(r/'05 对照旧稿.txt').read_bytes()
w=subprocess.check_output(['git','-C',O,'show',wiki+':data/wikitext/枪杆子里面出政权.txt'])
if export:
 raw=Path('raw253.tmp').read_bytes()
 source=Path('760983.tmp').read_bytes()
else:
 raw=(d/'原发.json').read_bytes()
 source=(d/'北朝.md').read_bytes()
assert sha(source)=='d0e6ef5f0ff097ae657565248db620f2cef862c3246151841e63453123bff3f1'
for f,b in [('00 存本.txt',orig),('原发.json',raw),('北朝.md',source),('旧页.txt',w)]:store(d/f,b)
x=w.decode().splitlines();o=orig.decode().splitlines();t=source.decode().splitlines()
assert len(o)==377 and n(orig)==41748 and all(not l for l in o[1::2])
assert x[473].strip()==o[354]=='出幺蛾子啦'and '未完结'in x[25]and '760983'in x[7]
assert '李正韦'in x[438]and '李正伟'in x[497]
idx=[j for j,l in enumerate(t)if l.endswith(' 发表了：')]
posts=json.loads(raw)['posts'];assert len(posts)==len(idx)==673
assert norm(alt.decode())==norm(''.join(t[713:720]))
assert norm(alt.decode())not in norm(orig.decode())
edits=[(45,474,'“','”'),(45,517,'”','“'),(45,521,'“','”'),(111,648,'”','“'),(111,len(o[110])+1,'','”'),(137,115,'“','”'),(195,275,'','“')]
ed=[['编号','续校行','原列','原字','选本','依据']]
for i,j,a,b in edits:
 s=o[i-1];assert s[j-1:j-1+len(a)]==a
 o[i-1]=s[:j-1]+b+s[j-1+len(a):]
 ed.append(['2523',i,j,a,b,{45:'两个称谓的引号方向',111:'答道后接直接引语，下一段回到叙述，句末补闭引',137:'引语结束后接叙述',195:'问答交替，答语句末已有闭引，句首补开引'}[i]+'，编辑判断'])
table(root/'serial-edits-253.csv',ed)
plan=[(1,0),(27,8),(43,112),(49,159),(71,160),(77,269),(81,271),(85,272),(93,311),(101,345),(115,358),(145,360),(151,451),(165,462),(181,467),(187,505),(191,508),(195,516),(199,519),(207,526),(213,531),(223,539),(231,547),(249,548),(259,551),(263,557),(271,571),(311,584),(323,621),(355,638),(365,639)]
ch=[['编号','顺序','分件名','起行','止行','非空白字符','SHA256','来源']]
ann=[['编号','顺序','分件名','非空白字符','SHA256','来源']]
maprows=[['编号','续校起行','续校止行','北朝对照发文号','北朝发文行','首行同文长度','分件','附录','存档发文SHA256','对照']]
def appendix(label,b,u):
 j=len(ann);ann.append(['2523',j,label,n(b),sha(b),u]);store(d/f'附录/{j:03}.txt',b);return j
full=b''
for (a,i),(after,_)in zip(plan,plan[1:]+[(379,0)]):
 row=posts[i];assert row['uid']==108065 and 'ぱるる大好き！'in t[idx[i]]
 pid=row['pid'];u=north+f'#L{idx[i]+1}-L{idx[i+1]-2}'
 z=after-2;main=[];notes=[];serial='';aux=''
 for j in range(a,z+1,2):
  line=o[j-1]
  (notes if a in [1,71,145,249]or j==323 or line.startswith('〔图注')else main).append(line)
 def pack(ls):return ('\n\n'.join(ls)+'\n').encode()
 if main:
  serial=len(ch);b=(b'\n'if full else b'')+pack(main)
  ch.append(['2523',serial,'连载分件'+str(serial),len(full.splitlines())+1,len((full+b).splitlines()),n(b),sha(b),u])
  store(d/f'分章/{serial:03}.txt',b);full+=b
 if notes:aux=appendix({1:'开篇说明、提纲与征集',71:'作者说明与图注',145:'补充设定',249:'附图说明',323:'更名说明'}.get(a,'原稿'+str(a)+'行起的图注'),pack(notes),u)
 anchor=norm(o[a-1 if a!=355 else 356]);other=norm(''.join(t[idx[i]+1:idx[i+1]]))
 assert anchor in other,(a,i,len(anchor))
 maprows.append(['2523',a,z,pid,idx[i]+1,len(anchor),serial,aux,sha(row['content'].encode()),u])
appendix('北朝早期异稿11938465，四段全存',alt,north+'#L710-L720')
store(d/'02 整理正文.txt',full)
table(root/'serial-map-253.csv',maprows);table(d/'目录.csv',ch);table(d/'附录目录.csv',ann)
base=norm(orig.decode());wiki_body=norm(w.decode())
assert len(ch)==28 and len(ann)==25 and len(maprows)==32
assert n(full)==39744 and sum(l.startswith('〔图注')for l in o)==45
assert all(norm(l)in wiki_body for l in o if l and not l.startswith('〔图注'))
assert all(norm(l)in base for l in full.decode().splitlines())
assert all(l.count('“')==l.count('”') for l in full.decode().splitlines())
if not export:
 assert (P/'sources/cloud/chapters-253.csv').read_bytes()==(d/'目录.csv').read_bytes()
 assert (P/'sources/cloud/annex-253.csv').read_bytes()==(d/'附录目录.csv').read_bytes()
print('2523续校稿、原页、31条发文、27个分件和24份附录核合')
