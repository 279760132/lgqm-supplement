"""复验2334两版，第四参数为北朝书库。私存根目录、补遗根目录、原书库根目录。"""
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
k='2334';d=root/k if build else V/'cloud/273/2334'
p='data/wikitext/将欧洲踩在脚下.txt'
u='https://github.com/lzjluzijie/lgqm/blob/'+rev+'/'+p
wiki=subprocess.check_output(['git','-C',O,'show',rev+':'+p])
file(d/'原档/将欧洲踩在脚下.txt',wiki);w=wiki.decode().splitlines()
src=next((V/'library').glob('*续校/*/2334 *'))
b=(src/'02 正文.txt').read_bytes();old=(src/'05 对照旧稿.txt').read_bytes()
file(d/'00 存本.txt',b);file(d/'原档/第一版存本.txt',old)
assert size(b)==19179 and size(old)==11104 and '未完结'in ''.join(w[:32])
ch=[['编号','顺序','分件名','起行','止行','非空白字符','SHA256','来源']]
ann=[['编号','顺序','分件名','非空白字符','SHA256','来源']]
blocks=[['编号','版本','存本起','存本止','去向','顺序','说明','原段SHA256','来源']]
marks=[['编号','版本','存本行','起位','止位','事项','原行SHA256','来源']]
pictures=[['编号','旧页行','存本行','文件名','原行SHA256','来源']]
pos=1;readbook=b''
for ver,data,spans in [
 ('第一版',old,[(1,'开篇说明'),(5,'旧题与博铺港'),(35,'旧稿人物与家庭'),(139,'约定和往事'),(173,'新春说明'),(175,'旧稿续段与时局'),(216,'')]),
 ('第二版',b,[(1,'+原题'),(3,'重开说明'),(5,'+库尔特的信'),(31,'+船上集结'),(79,'+发现远船'),(101,'+离港'),(109,'撤换人物前的牌局'),(119,'改稿说明及纪年'),(129,'+改订后的牌局'),(187,'注一至六'),(231,'+巡视甲板'),(267,'注一至四及四图'),(297,'+登高辨船'),(303,'+叙述中的舰队背景'),(324,'')])]:
 ls=data.decode().splitlines(True)
 assert len(ls)==spans[-1][0]-1
 lim=(35,326) if ver=='第一版' else (327,767)
 lmap={};lines=[]
 for y in range(lim[0],lim[1]+1):
  x=w[y-1].strip()
  if not x or x.startswith(('<','{{','}}')):continue
  if x.startswith('[[Image:'):
   fn=x.split('|',1)[0][8:];caption=x.split("'"*3)[1]
   assert caption in fn
   x='〔图注 '+caption+'〕'
   pictures.append([k,y,2*len(lines)+1,fn,h(w[y-1].encode()),u+'#L'+str(y)])
  x=x.strip('=').replace("'"*3,'')
  lmap[len(lines)*2+1]=y;lines.append(x)
 assert lines==[s.rstrip('\n')for s in ls[::2]],(len(lines),len(ls[::2]))
 assert set(ls[1::2])=={'\n'}
 if ver=='第二版':
  assert '姬信'in ls[112]and '乐琳'in ls[112]and '乐琳'in ls[122]and '撤下'in ls[124]and '谭明'in ls[134]and '海林'in ls[138]
  assert ls[94].endswith('！\n')and ls[94].count('“')-ls[94].count('”')==1 and '阿切尔'in ls[96]
 for n,x in enumerate(ls,1):
  for m in re.finditer(r'[*＊]+',x):
   marks.append([k,ver,n,m.start()+1,m.end(),'遮字待核',h(x.encode()),u+'#L'+str(lmap[n])])
  if ver=='第二版' and n==95:
   marks.append([k,ver,n,len(x),len(x),'在换行前补右双引号',h(x.encode()),u+'#L'+str(lmap[n])])
 rebuilt=b''
 for (a,name),(e,_)in zip(spans,spans[1:]):
  z=e-1;url=u+f'#L{lmap[a]}-L{lmap[z if z%2 else z-1]}'
  raw=''.join(ls[a-1:z]).encode();x=raw
  if name.startswith('+'):
   title=name[1:];dest='分章';j=len(ch)
   if a<=95<=z:x=x.replace(ls[94].encode(),(ls[94][:-1]+'”\n').encode(),1)
   stop=pos+len(x.splitlines())-1
   ch.append([k,j,title,pos,stop,size(x),h(x),url]);pos=stop+1;readbook+=x
  else:
   title=name;dest='附录';j=len(ann);ann.append([k,j,ver+'·'+name,size(x),h(x),url])
  file(d/f'{dest}/{j:03}.txt',x)
  blocks.append([k,ver,a,z,dest,j,title,h(raw),url])
  chunk=(d/f'{dest}/{j:03}.txt').read_bytes()
  if x!=raw:
   parts=chunk.splitlines(True);assert parts[95-a].endswith('”\n'.encode())
   parts[95-a]=parts[95-a][:-4]+b'\n';chunk=b''.join(parts)
  rebuilt+=chunk
 assert rebuilt==data
assert readbook.decode().count('“')==readbook.decode().count('”') and len(marks)==6
file(d/'02 整理正文.txt',readbook)
table(d/'目录.csv',ch);table(d/'附录目录.csv',ann)
for name,ls in [('blocks',blocks),('marks',marks),('images',pictures)]:table(root/f'europe-{name}-273.csv',ls)
north='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
references=[['编号','主题','行号','核对','原行SHA256','来源']]
for tid,n,sign,note in [('613300',188,'2154894175','第一帖'),('613300',190,'2158635665','第二帖'),('613300',1738,'----','旧索引未署名'),('613300',1740,'ft1603586','第二帖署名'),('652460',2038,'未完结','同人辑录564号')]:
 path='content/beichao/'+tid+'.md'
 line=subprocess.check_output(['git','-C',sys.argv[4],'show',north+':'+path]).decode().splitlines()[n-1]
 assert sign in line and '将欧洲踩在脚下'in line
 references.append([k,tid,n,note,h(line.encode()),'https://github.com/lzjluzijie/beichao/blob/'+north+'/'+path+'#L'+str(n)])
table(root/'europe-sources-273.csv',references)
if not build:
 for f,g in [('目录','chapters'),('附录目录','annex')]:assert (d/(f+'.csv')).read_bytes()==(root/f'{g}-273.csv').read_bytes()
print(size(readbook),h(readbook),len(ch)-1,len(ann)-1)
snapshots=[['编号','灰机修订','首版段数','二版段数含图注','网页SHA256','正文区SHA256','来源']]
for i,rid in enumerate(['30732','8724']):
 f=d/f'原档/灰机-{rid}.txt'
 if build or len(sys.argv)>5 and sys.argv[5]!='-':
  from lxml import html as parser
  source=Path('leads273'if build else sys.argv[5])/f'2334-wiki{i}.tmp'
  raw=source.read_bytes();assert ('wgRevisionId":'+rid+',')in raw.decode()
  text=parser.fromstring(raw).xpath('//*[@id="mw-content-text"]')[0].text_content()
  assert not re.search(r'https?://|cookie|token|sid=',text,re.I)
  file(f,text.encode());digest=h(raw)
 else:digest=['6a7471762903a8031f11adc76bf52cd25c96f41de8c6e3dc66114439bb00c979','aa4b79078c52b305d303b3a1d7059eab5531f64a8d31b9e87f66f7209cc36094'][i]
 txt=''.join(f.read_text().split());cursor=0
 for story in [old,b]:
  for x in story.decode().splitlines()[::2]:
   line=''.join(x.removeprefix('〔图注 ').removesuffix('〕').split())
   cursor=txt.index(line,cursor)+len(line)
 assert cursor==len(txt)
 assert [len(v)for v in re.findall(r'\*+',txt)]==[2,3,3,2]
 meta=d/f'原档/2334-wiki{i}.json'
 if build:file(meta,Path(f'leads273/2334-wiki{i}.json').read_bytes())
 url=json.loads(meta.read_text())['archived_snapshots']['closest']['url'].replace('http://web.archive.org/','https://web.archive.org/')
 snapshots.append([k,rid,108,162,digest,h(f.read_bytes()),url])
table(root/'europe-snapshots-273.csv',snapshots)
