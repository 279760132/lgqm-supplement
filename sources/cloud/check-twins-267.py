"""复验2690和2903。私存根目录、补遗根目录、原书库根目录。"""
import csv,re,json,hashlib,sys,html,unicodedata,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
V,P,O=map(Path,sys.argv[1:4]);root=Path(__file__).resolve().parent;build='--build'in sys.argv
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
rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def read(path):
 x=subprocess.check_output(['git','-C',O,'show',rev+':'+path])
 file(d/'原档'/Path(path).name,x)
 return x.decode().splitlines(),'https://github.com/lzjluzijie/lgqm/blob/'+rev+'/'+path
def annex(name,x,url):
 j=len(ann);file(d/f'附录/{j:03}.txt',x);ann.append([k,j,name,size(x),h(x),url])
for k,i in [('2690',107),('2903',33)]:
 d=root/k if build else V/('cloud/267/'+k)
 ch=[['编号','顺序','分件名','起行','止行','非空白字符','SHA256','来源']]
 ann=[['编号','顺序','分件名','非空白字符','SHA256','来源']]
 src=next((V/'library').glob('*续校/*/'+k+' *'))
 b=(src/'02 正文.txt').read_bytes();file(d/'00 存本.txt',b);ls=b.splitlines(True)
 assert ls[i]==b'\n'
 x=b''.join(ls[i-1:i+1]);main=ls[:i-1]+ls[i+1:];file(d/'02 整理正文.txt',b''.join(main))
 if k=='2690':
  w,u=read('data/wikitext/穿越者的明末大乱斗.txt')
  w2,u2=read('data/wikitext/脑洞开始···上回那个同人因为重装系统完蛋后我就没接着写.txt')
  assert all('尚武之风'in ''.join(t)and '未完结'in ''.join(t)for t in [w,w2])
  a=(src/'03 附录.txt').read_bytes();file(d/'原档/续校附录.txt',a)
  assert all(l in '\n'.join(w2) for l in a.decode().splitlines()[2:])
  assert a.decode().splitlines()[0]in w[681]and x.decode().strip()in w[166]
  annex('第四章后说明',x,u+'#L167')
  annex('暂停更新说明',b''.join(a.splitlines(True)[:2]),u+'#L682')
  annex('另帖短版',b''.join(a.splitlines(True)[2:]),u2)
  spans=[1,33,47,85,107,159,219,303,377,449,556]
  loc=[36,74,94,138,175,233,299,403,483,561,675]
 else:
  w,u=read('hugo/content/2020/_index.md')
  a=(src/'01 卷首.txt').read_bytes();file(d/'原档/续校卷首.txt',a)
  assert a.decode().splitlines()==w[9:14] and 'author: 梦一场'in w and ' - 未完结'in w
  for j,label in enumerate(['创作说明','大纲','纪念出版序言']):
   annex(label,b''.join(a.splitlines(True)[2*j:2*j+2]),u+'#L'+str(10+2*j))
  spans=[1,11,33,41,52]
 for n,(start,end)in enumerate(zip(spans,spans[1:]),1):
  chunk=b''.join(main[start-1:end-1]);t=chunk.decode().splitlines()
  if k=='2690':
   begin,stop=loc[n-1],loc[n]-1;pos=begin-1
   for line in filter(None,t):
    pos=next(q for q in range(pos,stop)if line in w[q])+1
   title=t[2 if n==1 else 0];url=u+f'#L{begin}-L{stop}'
  else:
   w,u=read(f'hugo/content/2020/{n:04}.md')
   lines=[l for l in w[6:]if l and l!='---------']
   if n==2:
    assert lines.pop()==x.decode().strip()and w[22]=='---------'
    annex('第二章后借名说明',x,u+'#L23-L25')
   if n==4:assert w[17]=='---------' and t[-1]==w[-1]
   assert lines==list(filter(None,t))
   title=w[3].split('-',1)[1];url=u+'#L4-L'+str(21 if n==2 else len(w))
  file(d/f'分章/{n:03}.txt',chunk);ch.append([k,n,title,start,end-1,size(chunk),h(chunk),url])
 assert b''.join(main[:i-1])+x+b''.join(main[i-1:])==b
 table(d/'目录.csv',ch);table(d/'附录目录.csv',ann)
 if not build:
  for name,items in [('chapters',ch),('annex',ann)]:
   assert [r for r in csv.reader((root/(name+'-267.csv')).open(encoding='utf-8-sig'))if r[0]==k]==[list(map(str,r))for r in items[1:]]
 print(k,size(b''.join(main)),h(b''.join(main)))
