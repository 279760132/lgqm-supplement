"""参数为补遗库、私库、本批目录、北朝只读库。加 --build 可在工作目录生成核验表。"""
from pathlib import Path
import csv,hashlib,io,sys,unicodedata,subprocess,difflib,re
if not __debug__:raise SystemExit('须启用断言')
P,V,D,N=map(Path,sys.argv[1:5]);C=P/'sources/cloud'
def sha(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def put(p,b):
 if '--build' in sys.argv:
  p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 else:assert p.read_bytes()==b,p
def write(p,rs):
 f=io.StringIO();csv.writer(f,lineterminator='\n').writerows(rs)
 put(p,f.getvalue().encode('utf-8-sig'))
a='S0114';k='S0114-10';d=D/k
g=[x for x in rows(P/'sources/collection-12-parts.csv')if x['编号']==a]
assert len(g)==11
one,two,last,idx,branch=[g[i]for i in (0,1,6,7,10)]
assert [r['发文号或旧稿定位']for r in [idx,one,branch,two,last]]==['532491476','532491477','532491536','532492674','532598575']
assert branch['分件署名']=='量子玫瑰' and branch['日期']=='2022-10-8 12:10:36'
old=V/'cloud/038'/a
raw=(old/'附录/004.txt').read_bytes()
assert sha(raw)==branch['分件 SHA-256'] and raw==(V/'cloud/013'/a/'附录/004.txt').read_bytes()
assert sha((old/'附录/001.txt').read_bytes())==idx['分件 SHA-256'] and '10月9日更新' in (old/'附录/001.txt').read_text()
s=raw.splitlines(keepends=True);body=b''.join(s[2:]);note=b''.join(s[:2])
assert len(s)==17 and '2022-10-8 16:32' in s[0].decode() and not s[1].strip()
assert size(raw)==674 and len([x for x in body.splitlines()if x])==8
assert '玄妙观' in s[2].decode()and '龙川县人民政府' in s[16].decode()
main=(old/'02 整理正文.txt').read_bytes()
assert '封条' in main.splitlines()[10].decode() and '王大' in main.splitlines()[12].decode()
for n,b in [('00 存本.txt',raw),('02 整理正文.txt',body),('分章/001.txt',body),('附录/001.txt',note)]:put(d/n,b)
url=branch['阅读地址']
write(d/'目录.csv',['编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源'.split(),[k,1,'第10楼另署分支',1,15,size(body),sha(body),url]])
write(d/'附录目录.csv',['编号 顺序 分件名 非空白字符 SHA256 来源'.split(),[k,1,'编辑时间',size(note),sha(note),url]])
labels=['母帖分支目录','原第一节末出现封条','另署八段，编辑时间另存','原第二节从王大视角写起','原第七节末']
w=['归属 署名 发文时间 发文号 位置 原件SHA256 来源'.split()]
for r,label in zip([idx,one,branch,two,last],labels):w.append([k if r==branch else a,r['分件署名'],r['日期'],r['发文号或旧稿定位'],label,r['分件 SHA-256'],r['阅读地址']])
write(D/'fork-217.csv',w)
print(k,size(body),sha(body),size(note))
rev='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa';path='content/beichao/552697.md'
x=subprocess.check_output(['git','-C',N,'show',rev+':'+path]).decode().splitlines()
assert '提前完结' in x[3441] and '旅顺攻略' in x[3441]
out=['编号 件次 题名 选本SHA256 选本归一字 北朝归一字 北朝归一SHA256 异文处数 北朝正文行 结论 旧帖'.split()]
for j,ln in enumerate([12,246,1224,2358,2422,2484,2530,2588,2670,2748,2908,3048,3112],8):
 end=x.index('---------',ln)
 while not x[end-1].strip():end-=1
 content=(C/f'text/2553/chapters/{j:03}.txt').read_bytes()
 chapter=content.decode()
 h=chapter.splitlines()[2 if j==8 else 0]
 f=norm(chapter);g=norm(''.join(x[ln-1:end]))
 assert '波尔布特 于 2014-10-14' in ''.join(x[ln-10:ln])
 f=f[f.index(norm(h)):];g=g[g.index(norm(h)):]
 ops=[(s,e,p,q)for o,s,e,p,q in difflib.SequenceMatcher(None,f,g,autojunk=False).get_opcodes()if o!='equal']
 assert len(ops)=={16:3,19:6}.get(j,0)
 if j==16:assert g[-11:]==g[-22:-11] and g[:-11]==f[:14]+f[15:42]+f[43:]
 if j==19:assert '玉米土豆' in g and '玉米土豆' not in f
 out.append(['2553',j,h,sha(content),len(f),len(g),sha(g.encode()),len(ops),f'{ln}至{end}',{16:'开头两处单字异文，北朝末尾重复11字',19:'作物、亩产及收获项目异文'}.get(j,'归一相同'),f'https://github.com/lzjluzijie/beichao/blob/{rev}/{path}#L{ln}-L{end}'])
write(D/'port-217.csv',out)
print(len(out)-1,'节',sum(x[7]==0 for x in out[1:]),'相同')
