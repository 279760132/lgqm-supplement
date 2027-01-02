"""用第053批、406校表及锁定的旧书库复验。参数为私存库、补遗库、原书库。"""
import sys,csv,hashlib,runpy,re,unicodedata
from pathlib import Path
assert __debug__
v,p,o=map(Path,sys.argv[1:4]);c=p/'sources/cloud'
key='2077-01';make='--make' in sys.argv;w=Path('trade493') if make else c
f=w/key if make else c/'text'/key
def read(path):return list(csv.DictReader(path.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def table(path,ls):
 if make:
  with path.open('w',encoding='utf-8-sig',newline='') as t:
   out=csv.DictWriter(t,ls[0],lineterminator='\n');out.writeheader();out.writerows(ls)
 assert read(path)==ls,path
def test(path,b):
 if make:path.parent.mkdir(exist_ok=True,parents=True);path.write_bytes(b)
 assert path.read_bytes()==b,path
allrules=runpy.run_path(str(c/'check-trade-406.py'))['verify'](p,v,o)
assert allrules==read(c/'trade-406.csv')
d=v/'cloud/053/2077'
q=[r for r in read(c/'chapters-053.csv') if r['编号']=='2077']
assert len(q)==12 and q[10]['起行']=='239'
raw=b''.join((d/f'分章/{i:03}.txt').read_bytes()for i in range(1,11))
assert sha(raw)=='8b4802a6862262b85c3a72385fc4e011aa94781338873a3012258c8f4682f583'
s=raw.decode().splitlines(True);assert len(s)==238 and s[-1]=='\n' and '副组长' in s[236]
def apply(rows,undo=False):
 for r in rows:
  i,j=int(r['底稿行'])-1,int(r['底稿列'])-1
  x,y=r['原字'],r['试校']
  if undo:x,y=y,x
  assert s[i][j:j+len(x)]==x
  s[i]=s[i][:j]+y+s[i][j+len(x):]
edits=[r for r in allrules if int(r['底稿行'])<=238]
assert len(edits)==3
table(w/'trade-edits-493.csv',[dict(选本=key,**r,处理='按编辑判断采纳，原件不改')for r in edits])
apply(edits)
body=''.join(s[:-1]).encode()
assert sha(body)=='ada18b3b08dc4ab5a101537a3a55adf04c999d607e9da96948c0cdf64606713c'
test(f/('02 整理正文.txt'if make else 'manuscript.txt'),body)
ch=[];logs=[];parts=[]
for i,r in enumerate(q[:10],1):
 lo,hi=int(r['起行']),min(237,int(r['止行']))
 assert lo==1+sum(len(b.splitlines()) for b in parts)
 b=''.join(s[lo-1:hi]).encode();parts.append(b)
 test(f/('分章'if make else 'chapters')/f'{i:03}.txt',b)
 ch.append(dict(r,编号=key,止行=str(hi),非空白字符=str(size(b)),SHA256=sha(b)))
 logs.append(dict(编号=key,节=str(i),母稿行=r['起行']+'–'+r['止行'],母稿分章SHA256=r['SHA256'],选本分章SHA256=sha(b),校订行='、'.join(x['底稿行']for x in edits if int(x['分件'])==i) or ('去章际空行238' if i==10 else '无'),来源=r['来源']))
assert b''.join(parts)==body
table(w/'trade-map-493.csv',logs)
table(f/'目录.csv'if make else c/'chapters-493.csv',ch)
url=q[0]['来源'].split('#')[0]+'#L35-L265'
if make:
 table(f/'来源与校记.csv',[dict(编号=key,作品='东亚大贸易圈的诞生·第一章 “历史搅动值”评估',署名='太湖仓管小杨',基线='母稿分选493',分类='A',云端存档='公开选本及分章，旧原档保留',选用范围='第一章第一至十节，评估小组至贸易组任命。第053批第1至237行',非空白字符=str(size(body)),存本SHA256=sha(body),制作核查='项目记录未见同稿，别题商在东亚。母号不重排',来源=url,复核说明='章内收束为编辑判断')])
else:
 e,=read(c/'editions-493.csv')
 assert e['基线SHA256']==sha(raw) and e['整理SHA256']==sha(body)
 assert next(r for r in read(c/'catalog.csv')if r['编号']==key)['存本SHA256']==sha(body)
s=body.decode().splitlines(True)+['\n'];apply(edits,True)
assert ''.join(s).encode()==raw
print('2077-01 十节、三处采纳及回退核合',size(body),len(re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',body.decode()).casefold())))
