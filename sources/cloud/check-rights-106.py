"""第106批。核对赵学浩回帖、前批书目指纹及旧版授权检索差异，只读本地 Git。"""
import re,csv,hashlib,io,sys,tarfile,subprocess,unicodedata
from pathlib import Path
from collections import defaultdict
from html import unescape
from functools import lru_cache
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
hr='8f230206025d0cdf9686bd2cbf62e90e3984727a'
def canon(s):return ''.join(x for x in unicodedata.normalize('NFKC',unescape(s)).casefold()if x.isalnum())
def docs(repo,rev,prefix):
 p=subprocess.Popen(['git','-C',repo,'archive',rev,'--',prefix],stdout=subprocess.PIPE)
 with tarfile.open(fileobj=p.stdout,mode='r|') as archive:
  for f in archive:
   if f.isfile() and Path(f.name).stem.isdecimal() and f.name.lower().endswith('.md'):
    yield int(Path(f.name).stem),archive.extractfile(f).read().decode('utf-8-sig').splitlines()
 assert p.wait()==0
def aliases(book):
 names={'Scat','scatfish','赵学浩','海盗','雪甲午耻','wergonull','狂热祭司','Bart尚2','Hrdley','东莞义士','梦回汉唐我为尊','希奇虫子','hero2468','hero3468','金大酱','jindajiang','汉家天子使'}
 for x in book:
  if x['编号']in ('F19','S0796','S0856'):continue
  for s in x['署名'].split(' / '):names.add(s.split('（')[0])
 return sorted({canon(s)for s in names})
def flagged(repo,rev,prefix,names):
 head=re.compile(r'^(.+?) 于 (\d+-\d+-\d+ \d+:\d+:\d+) 发表了：$')
 key=re.compile(r'转载|转贴|转帖|转发|注明.{0,12}出处|署名.{0,12}使用|原文链接|保留.{0,12}版权|转(到|去|上|至)|搬运|禁止搬|不许搬|欢迎搬|授权|请勿传播|许可传播|任意发布|准许发布|无需同意|外站|复制传播|无须许可|无需授权|可自由|可随意|随便[搬用转取发拿]|爱转|随意[搬用转取发拿]|github|授权协议|ccby|可放出|可以发到|收录|署名非商业|公共领域|知识共享|创作共用|自由[使用][用权]|cc0|谁都可以[用发拿]',re.I)
 found={};total=0;files=0
 for num,t in docs(repo,rev,prefix):
  files+=1
  slots=[(j,canon(m[1]),m[2])for j,s in enumerate(t)if (m:=head.fullmatch(s))]
  for z,(j,a,date)in enumerate(slots):
   if a not in names:continue
   total+=1
   k=slots[z+1][0] if z+1<len(slots)else len(t);text=''.join(s for s in t[j+1:k]if s.strip()and not s.lstrip().startswith(('>','---','![')))
   if not re.search(r'[转轉搬覆公授许贴自原随爱收名用權权創知创备CcGg]',text):continue
   text=canon(text); hits=tuple(sorted(set(m[0]for m in key.finditer(text))))
   if hits:found[(num,a,date)]=(j+1,hits)
 return files,total,found
def delta(book,north,names):
 a,b,x=flagged(book,hr,'hugo/content/9025',names)
 c,d,y=flagged(north,nr,'content/beichao',names)
 assert a==c==5399
 added=sorted((k[0],k[1],j,sorted(set(h)-set(y.get(k,(None,()))[1])))for k,(j,h)in x.items()if set(h)-set(y.get(k,(None,()))[1]))
 later=sorted((k[0],k[1],j,sorted(set(h)-set(x.get(k,(None,()))[1])))for k,(j,h)in y.items()if set(h)-set(x.get(k,(None,()))[1]))
 return len(names),b,d,len(x),len(y),added,later
pr='e418344951b3dde587b57ddeb74b3898775a50f5'
sr='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(root,rev,name):
 return subprocess.check_output(['git','-C',root,'show',rev+':'+name]).decode('utf-8-sig')
def run(book,north,mirror,pub,private=None):
 def records(f):
  def idx(t):
   a=list(csv.DictReader(io.StringIO(t)))
   d={r['编号']:r for r in a}
   assert len(a)==len(d)
   return d
  return idx(read(pub,pr,f+'.csv'))
 def data(n):return records('sources/cloud/'+n)
 @lru_cache(None)
 def n(i):return read(north,nr,f'content/beichao/{i}.md').splitlines()
 @lru_cache(None)
 def m(i):return read(mirror,sr,f'content/9025/{i:06}.md').splitlines()
 @lru_cache(None)
 def old(i):return read(book,hr,f'hugo/content/9025/{i:06}.md').splitlines()
 ready=data('ready');public=data('text/index');scope=data('scope-105');delta105=data('review-105')
 assert set(ready)=={k for k,r in data('catalog').items()if r['分类']=='A'}=={k for k,r in records('production/list').items()if r['可开始制作']=='是'}
 assert len(ready)==838 and len(public)==760 and public.keys()<=ready.keys()
 assert set(ready)-set(public)==set(scope)|{'S0879'} and len(scope)==77
 assert {k for k,r in delta105.items()if r['分类']=='A'}=={'S0879'}
 extra=delta105['S0879']
 scope['S0879']=dict(extra,核稿批次='105',选本SHA256=extra['存本SHA256'],正文分件=extra['分件数'])
 assert sum(int(r['正文分件'])for r in scope.values())==217
 assert sum(int(r['非空白字符'])for r in scope.values())==273735
 for k,r in scope.items():
  assert (r['作品'],r['署名'],r['选本SHA256'],r['非空白字符'])==tuple(ready[k][s]for s in ['作品','署名','存本SHA256','非空白字符'])
  if private:
   f=private/'cloud'/r['核稿批次']/k/'02 整理正文.txt'
   assert sha(f.read_bytes())==r['选本SHA256']
 print('第105批末838项、760份公开选本、78项217件仅公开书目。','已复核78份存稿指纹。'if private else '')
 for topic,i,j,k in [(721244,1698,1696,1862),(721244,2056,2010,2423),(647222,4640,4270,6944),(647222,5912,5468,8894)]:
  assert canon(n(topic)[i-1])==canon(m(topic)[j-1])==canon(old(topic)[k-1])
 t=n(721244)
 assert t[1687].startswith('赵学浩 于 ')and len(t[1697])==86 and sha((t[1697]+'\n').encode())==extra['存本SHA256']
 assert t[2053].startswith('xuelindiao 于 ')and '临高启明WIKI'in t[2055]
 for doc,offset in [(t,2056),(m(721244),2010),(old(721244),2423)]:
  assert not any('发表了：'in s for s in doc[offset:])
 assert '收录的元老'in t[643] and '提议'in t[643]
 assert 'rtsl'in n(647222)[3207]and '同意'in n(647222)[3207] and '农相授权'in n(731190)[13]
 assert '外传'in n(647222)[4639] and '琉球风暴'in n(647222)[4639] and '打算写'in n(647222)[5911]
 assert n(647222)[5901]=='（完）' and n(647222)[5905].startswith('赵学浩 于 ')
 assert 'Smokey_Days'in n(746182)[9]and '真理办公室张好古'in n(746182)[15]
 print('S0879题署、原段及Wiki请求，2621完结与续作设想，S0722近题异作通过。')
 for tid,line in [(133347,2202),(683741,12),(687942,29448),(759060,24)]:
  assert re.search(r'https?://[^\s\]\)]+cc0',n(tid)[line-1],re.I)
 if '--byline'in sys.argv:
  p=pub/'sources/cloud/check-rights-100.py'
  import runpy
  assert sha(p.read_bytes())=='b5f01390a8fa6f4340acae12fcd3cc698e55c7ca49dafc0a8edd11b8b9e9b181'
  assert list(runpy.run_path(str(p))['inspect'](north,['赵学浩']))==[['赵学浩','108','436','14','0','1','692a394627a4dd40aa0d89258cf0745c3b06162f7eeb24e4e8f88c377b9217f5']]
  result=delta(book,north,aliases(scope.values()))
  assert result==(76,33837,33837,239,242,[],[(133347,'海盗',2178,['cc0']),(683741,'hero2468',10,['cc0']),(687942,'琼府县办刘主任',29442,['cc0']),(759060,'人畜无害小白免',10,['cc0'])]),result
  print('赵学浩108帖436楼和76个检索名两版各33,837楼的差异核验通过。')
if __name__=='__main__':
 args=[Path(x)for x in sys.argv[1:]if x!='--byline']
 if len(args)not in (4,5)or not __debug__:raise SystemExit('python3 -B check-rights-106.py 原书库 北朝库 同源镜像 补遗库 [授权存档] [--byline]')
 run(*args)
