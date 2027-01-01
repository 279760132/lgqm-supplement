"""复验第2739号。私存根目录、补遗根目录、原书库根目录。"""
import csv,re,json,hashlib,sys,html,unicodedata,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
V,P,O=map(Path,sys.argv[1:4]);root=Path(__file__).resolve().parent;build='--build'in sys.argv
d=root/'2739' if build else V/'cloud/257/2739'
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
def raw(name):
 b=(Path(name)if build else d/'原档'/(name[:-4]+('.json'if name.startswith('raw')else'.md'))).read_bytes();file(d/'原档'/(name[:-4]+('.json'if name.startswith('raw')else'.md')),b);return b
b=next((V/'library').glob('*续校/*/2739 */02 正文.txt')).read_bytes()
file(d/'00 存本.txt',b);file(d/'02 整理正文.txt',b)
r=json.loads(raw('raw614921.tmp'))['posts'];q=json.loads(raw('raw669351.tmp'))['posts']
t=raw('614921.tmp').decode().splitlines()
w=subprocess.check_output(['git','-C',O,'show','a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/肇庆之战.txt'])
file(d/'原档/原库旧页.txt',w)
assert '未完结'in w.decode()and '===14.==='in w.decode()and '===15'not in w.decode()
idx=[i for i,l in enumerate(t)if l.endswith(' 发表了：')]
assert len(r)==len(idx)==132
lines=b.decode().splitlines(True)
parts=[i for i,l in enumerate(lines)if re.fullmatch('[0-9]+[.]?',l.strip())]+[len(lines)]
assert len(parts)==16
u='https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/'
def body(v):
 return html.unescape(re.sub('<[^>]+>','',re.sub('<i class="pstatus">.*?</i>','',v['content'],flags=re.S)))
ch=[['编号','顺序','分件名','起行','止行','非空白字符','SHA256','来源']]
mp=[['编号','节','固定发文号','作者号','原发日时','北朝发文行','归一长度','归一SHA256','原发内容SHA256','原页核对','来源']]
ww=norm(w.decode())
for j,i in enumerate([0,43,51,60,64,67,77,82,87,92,98,105,119,122,126],1):
 v=r[i];assert v['uid']==83987 and t[idx[i]].startswith('Scat 于')
 a,z=parts[j-1:j+1];x=''.join(lines[a:z]).encode()
 assert int(lines[a].strip().strip('.'))==j and norm(x.decode())==norm(body(v))
 assert (all(norm(l)in ww for l in lines[a+1:z] if l.strip()))==(j<15)
 src=u+f'614921.md#L{idx[i]+1}-L{idx[i+1]-2}'
 file(d/f'分章/{j:03}.txt',x)
 ch.append(['2739',j,'第'+str(j)+'节',a+1,z,size(x),h(x),src])
 mp.append(['2739',j,v['pid'],v['uid'],v['post_time'],idx[i]+1,len(norm(x.decode())),h(norm(x.decode()).encode()),h(v['content'].encode()),'旧页逐段可定位'if j<15 else '旧页缺，续校稿已补',src])
assert r[130]['pid']==8575024 and [v['pid']for v in r[127:]if v['uid']==83987]==[8575024]
assert q[3]['uid']==r[0]['uid']==r[130]['uid']==83987 and q[3]['pid']==9087366 and '最近一直写不动'in body(q[3])
assert '李思雅'in t[1755] and '李华梅'in t[1755]
ann=[['编号','顺序','分件名','非空白字符','SHA256','来源']]
for j,(name,text,src)in enumerate([('作者说明写作困难',t[715],u+'614921.md#L714-L716'),('第十五节后答读者',t[1755],u+'614921.md#L1746-L1756'),('另帖作者答复',body(q[3]).strip().splitlines()[-1].strip(),u+'669351.md#L38-L48')],1):
 x=(text+'\n').encode()
 if j==3:assert '最近一直写不动'in text
 file(d/f'附录/{j:03}.txt',x);ann.append(['2739',j,name,size(x),h(x),src])
table(root/'zhaoqing-257.csv',mp);table(d/'目录.csv',ch);table(d/'附录目录.csv',ann)
assert size(b)==18155 and sum(x[5]for x in ch[1:])==18155
if not build:
 for f,g in [('目录','chapters'),('附录目录','annex')]:assert (d/(f+'.csv')).read_bytes()==(P/f'sources/cloud/{g}-257.csv').read_bytes()
print('Scat，15节全合，末节为',ch[-1][5],'字',h(b))
