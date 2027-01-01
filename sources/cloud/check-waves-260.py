"""复验第2494号。私存根目录、补遗根目录、原书库根目录。"""
import csv,re,json,hashlib,sys,html,unicodedata,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
V,P,O=map(Path,sys.argv[1:4]);root=Path(__file__).resolve().parent;build='--build'in sys.argv
d=root/'2494' if build else V/'cloud/260/2494'
def h(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def file(f,b):
 if build:f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 else:assert f.read_bytes()==b
def table(f,rs):
 if build:
  with f.open('w',encoding='utf-8-sig',newline='')as g:csv.writer(g,lineterminator='\n').writerows(rs)
 else:assert list(csv.reader(f.open(encoding='utf-8-sig')))==[list(map(str,r))for r in rs]
u='https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/'
def body(v):
 return html.unescape(re.sub('<[^>]+>','',re.sub('<i class="pstatus">.*?</i>','',v['content'],flags=re.S)))
def raw(name):
 data=(Path(name)if build else d/'原档'/name).read_bytes()
 file(d/'原档'/name,data);return data
k='2494';src=next((V/'library').glob('*续校/*/2494 *'))
b=(src/'02 正文.txt').read_bytes();file(d/'00 存本.txt',b)
w=subprocess.check_output(['git','-C',O,'show','a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/本土外的波涛.txt'])
file(d/'原档/原库旧页.txt',w);ww=norm(w.decode())
wiki='https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext/本土外的波涛.txt'
assert '未完结'in w.decode() and '2018-09-04'in w.decode()
r=json.loads(raw('raw748379.tmp'))['posts'];t=raw('raw748379.md').decode().splitlines()
idx=[i for i,l in enumerate(t)if l.endswith(' 发表了：')]
assert len(r)==len(idx)==84
ls=b.decode().splitlines(True)
assert all(norm(line)in ww for line in ls)
qt=[['编号','行号','列号','原符号','选用','原行SHA256','校后行SHA256','依据']]
for i,j,pre,post,note in [(19,11,'“','”','引语中器物名收引号'),(33,65,'”','“','英文问句开引号'),(337,36,'“','”','管诚子本节末发言结束'),(749,145,'','”','下段换焦公礼发言'),(793,18,'‘','’','固定称谓收单引号')]:
 a=ls[i-1];assert (a[j-1:j]==pre if pre else len(a.rstrip())==j-1)
 z=a[:j-1]+post+a[j-1+len(pre):];ls[i-1]=z
 qt.append([k,i,j,pre or '无',post,h(a.encode()),h(z.encode()),note])
s=''.join(ls)
assert norm(s)==norm(b.decode()) and s.count('“')==s.count('”')and s.count('‘')==s.count('’')
file(d/'02 整理正文.txt',s.encode())
ch=[['编号','顺序','分件名','起行','止行','非空白字符','SHA256','来源']]
mp=[['编号','节','发文号','作者号','原发时间','首行','北朝原发内容SHA256','归一SHA256','对照','来源']]
parts=[1,21,85,157,237,281,339,379,415,465,525,625,669,715,763,823,879,len(ls)+1]
for j,i in enumerate([0,1,2,6,20,21,22,28,32,35,40,42,46,50,56,59,69]):
 v=r[i];assert v['uid']==111891 and t[idx[i]].startswith('AE86涡轮增压型 于')
 a,z=parts[j:j+2];x=''.join(ls[a-1:z-1]).encode();q=norm(x.decode());y=norm(body(v))
 note='归一同文'
 if j==0:
  foot=norm(ls[18]);y=y[y.index('楔子野史的残章'):]
  assert y.count(foot)==1
  y=y.replace(foot,'')+foot;note='作者说明另列，硬盘注随旧页移至题末'
 if j==12:
  y='第'+y;note='原发题头十二节，旧页作第十二节'
 assert q==y,j
 url=u+f'748379.md#L{idx[i]+1}-L{idx[i+1]-2}'
 file(d/f'分章/{j+1:03}.txt',x)
 ch.append([k,j+1,ls[a-1].strip(),a,z-1,size(x),h(x),url])
 mp.append([k,j or '楔子',v['pid'],v['uid'],v['post_time'],idx[i]+1,h(v['content'].encode()),h(q.encode()),note,url])
assert [v['pid']for v in r[70:]if v['uid']==111891]==[12473281]
ann=[['编号','顺序','分件名','非空白字符','SHA256','来源']]
def add(name,x,url):
 j=len(ann);file(d/f'附录/{j:03}.txt',x);ann.append([k,j,name,size(x),h(x),url])
add('重修与合篇说明',(src/'01 卷首.txt').read_bytes(),wiki+'#L729-L740')
aa=(src/'03 附录.txt').read_text().splitlines(True);starts=[1,7,67,121,199,265,373,471,len(aa)+1];wi=[37,49,112,178,266,340,506,611,729]
for j,(a,z)in enumerate(zip(starts,starts[1:])):
 add('第一版·'+(aa[a-1].strip() if j else '前记'),''.join(aa[a-1:z-1]).encode(),wiki+f'#L{wi[j]}-L{wi[j+1]-1}')
assert '修文中'in t[1575] and t[1575] in body(r[81])
add('作者答复修订及续更地点',(t[1575]+'\n').encode(),u+'748379.md#L1576')
table(root/'waves-posts-260.csv',mp);table(root/'waves-quotes-260.csv',qt)
table(d/'目录.csv',ch);table(d/'附录目录.csv',ann)
if not build:
 for f,g in [('目录','chapters'),('附录目录','annex')]:assert (d/(f+'.csv')).read_bytes()==(P/f'sources/cloud/{g}-260.csv').read_bytes()
print(size(b),size(s.encode()),h(s.encode()),len(ann)-1)
