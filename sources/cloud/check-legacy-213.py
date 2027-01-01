"""查2234旧页、馆藏、分件及2019年存页。用法 python3 check-legacy-213.py 私存根 只读旧库 [idx591.tmp] [--candidate 批目录]"""
import hashlib,csv,re,io,subprocess,argparse,html,unicodedata
from pathlib import Path
from urllib.parse import unquote
if not __debug__:raise SystemExit('需启用断言')
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('private',type=Path)
parser.add_argument('original',type=Path)
parser.add_argument('snap',type=Path,nargs='?')
parser.add_argument('--candidate',type=Path)
arg=parser.parse_args()
base=Path(__file__).resolve().parent
V,O=arg.private,arg.original
build=__name__=='__assemble__'
k='2234';hist=V/'library/临高启明同人底稿总集'
d=(base if build else arg.candidate or V/'cloud/213')/k
def sha(b):return hashlib.sha256(b).hexdigest()
def hs(t):return sha(t.encode())
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def save(p,b):
 if build:
  p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 assert p.read_bytes()==b,p.name
def table(n,h,ls):
 f=io.StringIO();w=csv.writer(f,lineterminator='\n');w.writerow(h.split());w.writerows(ls)
 save(base/(n+'-213.csv'),f.getvalue().encode('utf-8-sig'))
def rows(p):
 with p.open(encoding='utf-8-sig',newline='')as g:return list(csv.DictReader(g))
r,=[x for x in rows(hist/'底稿索引.csv')if x['卷号']==k]
b=(hist/r['文件']).read_bytes();assert sha(b)==r['SHA256']=='2b2cc769ba14f6c5754f64f75b0cdd608431c037fdf9931f27153c0ee16bc1fc'
save(d/'00 存本.txt',b)
a=['']+b.decode('utf-8-sig').splitlines()
ids=[i for i,t in enumerate(a)if t]
assert ids==list(range(1,782,2))
url=r['来源'];rev,path=url.split('blob/')[1].split('/',1)
assert rev=='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
raw=subprocess.check_output(['git','-C',O,'show',rev+':'+unquote(path).split('#')[0]])
assert sha(raw)=='a0fd534a760c486e98874159429602adbee3e5cdbd9911efd9ee757183578447'
x=['']+raw.decode().splitlines()
assert r['作者']=='魏特曼艾文' and r['作者']in x[13] and '未完结'in x[27]
def strip(t):return re.sub('<[^>]*>','',t).replace("'''",'').strip('=').strip()
old=[j for j in range(39,1122)if strip(x[j])]
assert [strip(x[j])for j in old]==[a[i]for i in ids]
f,=V.glob('library/*续校/*/2234 */02 *.txt')
assert f.read_text().splitlines()==[a[i].split('http')[0] if i==183 else a[i]for i in range(1,782)if i not in [24,25]]
table('witness','编号 作品 署名 快照 旧页SHA256 底稿SHA256 续校SHA256 完结栏行号 状态',[[k,r['作品'],r['作者'],url,sha(raw),sha(b),sha(f.read_bytes()),27,'未完结']])
table('links','编号 旧页行 原发或作者入口',[[k,j,re.search(r'https?://[^\s\]]+',x[j]).group()]for j in [14,15,64,289]])
table('nodes','编号 旧行 原页行 旧段SHA256 页行SHA256',[[k,i,j,hs(a[i]),hs(x[j])]for i,j in zip(ids,old,strict=True)])
if arg.snap:
 page=arg.snap.read_bytes()
 assert sha(page)=='c6555e47134405f36977f9e0ed39e0c829535ae510e2c398b1237039846081cb'
 y=['']+page.decode().splitlines()
 assert 'wgRevisionId":9000,'in page.decode()and r['作者']in y[444]and '未完结'in y[450]
 def plain(t):return html.unescape(re.sub('<[^>]*>','',t)).strip()
 rendered=[j for j in range(470,1293)if plain(y[j])]
 marks=[]
 for i,j in zip(ids,rendered,strict=True):
  s=plain(y[j])
  assert s.replace('\xa0',' ')==a[i] and (s!=a[i])==(i in (49,51,53))
  marks.append([k,i,j,hs(y[j]),hs(s),'不换行空格'if s!=a[i]else '同文'])
 table('render','编号 旧行 存页行 存页行SHA256 解码段SHA256 比对',marks)
else:
 marks=rows(base/'render-213.csv')
 assert len(marks)==391
 for i,t in zip(ids,marks,strict=True):
  assert int(t['旧行'])==i and t['解码段SHA256']==hs(a[i].replace(' :','\xa0:')if i in (49,51,53)else a[i])
assert a[341]==a[371] and a[327]==a[731]and '起航' in a[371]and '起航'not in a[379]
assert a[183][136:].startswith('勋章看这里http')and a[25].startswith('http')
assert a[39].count('*')==2 and sum(s.count('*')for s in a)==41
assert a[621]=='海南(H).台湾(T),南洋(N)'and a[663].endswith('驻防H.')
assert '部队' in a[663] and '海上封锁'in a[735]
E=[];changes={}
def edit(i,j,u,v,n):
 assert a[i][j-1:j-1+len(u)]==u,(i,j)
 changes.setdefault(i,[]).append((j,u,v,n))
edit(39,57,')','）)','内层释义和外层史注各闭一次')
edit(127,96,')','','两处括注均已闭，末尾多一闭号')
edit(211,6,'','(','合计栏按169行军种名后列部署再接合计的格式配开括号')
edit(557,95,')','.','两类商船处置衔接，以句号隔开，后半另有成对括号')
edit(623,18,'(','','驻防示意第6项重开，参同段第11项')
edit(671,98,')','','账号说明同段只开一处，去重闭')
edit(311,3,'此次','','重字，参485同式人物介绍')
edit(743,3,'南洋','','机构名连写两次地名，参359、383')
edit(777,80,'截击','','同一谓语紧邻复写，共用后接宾语')
edit(383,6,'升','','同句正式升为前重复升，参359及333')
for i in ids:
 stars=[m.start()+1 for m in re.finditer(r'\*',a[i])]
 if i==683:
  assert stars==[26,29,32]and a[i][25:32]=='*椰成*暹逻*'
  for j in stars:edit(i,j,'*','、' if j==29 else '','两地并列，保留椰成原字，居中星作顿号')
 elif stars and i!=341:
  assert len(stars)%2==0
  for j in stars:edit(i,j,'*','','原星成对框示明文，去强调符')
edited=a[:]
for i in sorted(changes):
 t=a[i]
 for j,u,v,n in sorted(changes[i],reverse=True):
  oldt=t;t=t[:j-1]+v+t[j-1+len(u):]
  E.append([k,i,j,u,v,n,hs(oldt),hs(t)])
 edited[i]=t
 for j,u,v,n in sorted(changes[i]):
  assert t[j-1:j-1+len(v)]==v
  t=t[:j-1]+u+t[j-1+len(v):]
 assert t==a[i]
table('edits','编号 旧行 旧列 原符 新符 校记 改前段SHA256 改后段SHA256',E)
chap=[
 (a[1],[(1,23),(27,47)]),
 (a[99],[(99,177)]),
 ('1638年 · 元月与椰城战事',[(179,337)]),
 ('1638年 · 新加坡接电与升部',[(343,387)]),
 ('1638年 · 暹逻战事',[(389,489)]),
 ('1638年 · 六月至七月航报',[(491,557)]),
 ('1638年 · 八至十一月军政纪事',[(559,563),(585,613),(631,643),(665,665)]),
 ('1638年 · 十二月与马尼拉计划',[(667,693),(735,737)]),
 (a[739],[(739,781)])]
ann=[
 ('提案与勋章旧链接',[(25,25),(183,183)]),
 ('引子 · 南洋管理法案',[(49,97)]),
 ('四月十二日返航首记对照',[(339,341)]),
 ('八月陆军教导团序列',[(565,583)]),
 ('十月驻防示意与十一月陆军调整',[(615,629),(645,663)]),
 ('十二月作战计划两波编组',[(695,733)])]
P=[];A=[];used={i:''for i in ids};body=''
for folder,ls in [('分章',chap),('附录',ann)]:
 pos=1
 for num,(title,ranges) in enumerate(ls,1):
  chunk='';descr=[]
  for lo,hi in ranges:
   descr.append(str(lo)if lo==hi else f'{lo}–{hi}')
   for i in range(lo,hi+1,2):
    u,v=1,len(a[i]);t=edited[i]
    if i==183:
     if folder=='分章':v=136
     else:u=137
     t=a[i][u-1:v];descr[-1]+=(f'（183第{u}–{v}位）' if lo!=hi else f'第{u}–{v}位')
    used[i]+=a[i][u-1:v]
    A.append([k,i,u,v,folder,num,chunk.count('\n')+1,pos+chunk.count('\n'),hs(t)])
    chunk+=t+'\n'
  save(d/folder/('%03d.txt'%num),chunk.encode())
  lines=chunk.count('\n')
  P.append([k,folder,num,title,'、'.join(descr),pos,pos+lines-1,len(''.join(chunk.split())),hs(chunk)])
  if folder=='分章':body+=chunk
  pos+=lines
assert all(used[i]==a[i]for i in ids)and len(A)==392
assert not re.search(r'[＊*■□�]|https?://',body)
for t in body.splitlines():
 for o,c in ('()','（）','“”','‘’'):assert t.count(o)==t.count(c),o
paragraphs=[norm(t)for t in body.splitlines()if len(norm(t))>=19]
assert len(paragraphs)==len(set(paragraphs))
save(d/'02 整理正文.txt',body.encode())
table('positions','编号 类别 顺序 件名 旧稿范围 起行 止行 非空白字符 SHA256',P)
table('ranges','编号 旧行 首列 末列 类别 顺序 件内行 类内总行 选段SHA256',sorted(A))
print(k,len(chap),len(ann),len(E),len(''.join(body.split())),hs(body),'复核存页' if arg.snap else '核存页行表')
