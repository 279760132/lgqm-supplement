"""按固定版本复核第104批新增书目、分隔回帖授权和异题转贴。只读本地 Git。"""
import csv, hashlib, io, re, subprocess, tarfile, sys
from functools import lru_cache
from html import unescape
from pathlib import Path
from collections import defaultdict
here=Path(__file__).resolve().parent
pr='a87bfcbba4448693337616ba79dc90c16570a397'
wr='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
sr='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
hr='8f230206025d0cdf9686bd2cbf62e90e3984727a'
first='c3c1a3c4ba6825adbbe8123e342ed0d8c416d291'
change='be3ed9e09c1226e422aded04e42afa4528ce96d1'
def sha(b):return hashlib.sha256(b).hexdigest()
def git(repo,*args):return subprocess.check_output(['git','-C',repo,*args])
def read(repo,rev,name):return git(repo,'show',rev+':'+name).decode('utf-8-sig')
def table(t):return list(csv.DictReader(io.StringIO(t)))
def norm(t):return ''.join(c for c in unescape(t)if c.isalnum()).casefold()
def section(t,a,b):return norm(''.join(t[a-1:b]))
def docs(repo,rev,prefix):
 p=subprocess.Popen(['git','-C',repo,'archive',rev,'--',prefix],stdout=subprocess.PIPE)
 with tarfile.open(fileobj=p.stdout,mode='r|') as archive:
  for f in archive:
   if f.isfile() and f.name.lower().endswith('.md'):
    yield f.name,archive.extractfile(f).read().decode('utf-8-sig')
 assert p.wait()==0
def traced(repo,nr,which):
 head=re.compile(r'^(.+?) 于 (\d+-\d+-\d+ \d+:\d+):\d+ 发表了：$')
 mark=re.compile(r'^>\s*(.+?) 发表于 (\d+-\d+-\d+ \d+:\d+)')
 keyword=re.compile("请允许我将该")
 answer=re.compile(r'(?i)好[呀的吧啊哦]|没[有]?[意问]|同意|随[意便]|欢迎|自由|可[以转]|不同意|不行|[请禁勿]转|请[自便]|放心|为荣|ok\b|自便|请随|荣幸|光荣|没事|麻烦|承蒙|謝|谢谢|拿去|没啥|别转|无所谓|没关系|感激|支持|同意|没意见|可以|当然|你转|麻烦|留[下名]|署名|标明|乐意|劳驾|承蒙|请便|有劳|劳烦')
 for path,t in docs(repo,nr,'content/beichao'):
  lines=t.splitlines();p=[(i,m[1],m[2])for i,s in enumerate(lines,1) if (m:=head.fullmatch(s))]
  idx=defaultdict(list)
  for a,(i,name,date) in enumerate(p):
   stop=p[a+1][0]if a+1<len(p)else len(lines)+1
   own=[(j,s)for j,s in enumerate(lines[i:stop-1],i+1) if s.strip() and not s.startswith(('>','--','!['))]
   if name.casefold()in which and any(answer.search(s)for j,s in own):
    for j in range(i+1,stop):
     found=mark.match(lines[j-1])
     if not found:continue
     for b,o,r in idx[(found[1],found[2])]:
      if b+1>=a:continue
      yield [Path(path).stem,name,str(o),','.join(str(k)for k in r),str(i),str(j),','.join(str(k)for k,s in own if answer.search(s)),str(a-b)]
   r=[j for j,s in own if keyword.search(s)]
   if r:idx[(name,date)].append((a,i,r))
def who(ready):
 return set(q.split('（')[0].casefold()for r in ready for q in r['署名'].split(' / '))|{'scatfish','雪甲午耻','东莞义士','希奇虫子'}
def check(book,north,mirror,pub,private=None):
 def public(name):return read(pub,pr,'sources/cloud/'+name)
 def records(name):return table(public(name+'.csv'))
 def idx(rows):
  result={r['编号']:r for r in rows}
  assert len(result)==len(rows)
  return result
 @lru_cache(None)
 def n(i):return read(north,nr,f'content/beichao/{i}.md').splitlines()
 @lru_cache(None)
 def m(i):return read(mirror,sr,f'content/9025/{i:06}.md').splitlines()
 @lru_cache(None)
 def old(i):return read(book,hr,f'hugo/content/9025/{i:06}.md').splitlines()
 def wiki(title):return read(book,wr,'data/wikitext/'+title+'.txt').splitlines()
 def same(i,a,b,c,d):return section(n(i),a,b)==section(m(i),c,d)
 def title(text,pos,by):return text[pos-1].startswith(by+' 于 ')
 raw=(here/'rights-105.csv').read_bytes()
 assert sha(raw.replace(b'\r\n',b'\n'))=='4b63f9d4e34f80064cdd70e787aa0d042fbdbfb97d9ae6d76998aeb2cd6a5fcc'
 add=idx(table(raw.decode('utf-8-sig')))
 ready=idx(records('ready'));full=idx(records('text/index'));scope=idx(records('scope-104'))
 prod=idx(table(read(pub,pr,'production/list.csv')))
 assert set(ready)=={k for k,x in prod.items()if x['可开始制作']=='是'}=={x['编号']for x in records('catalog')if x['分类']=='A'}
 assert len(ready)==837 and len(full)==760 and full.keys()<=ready.keys()
 assert len(scope)==71 and len(add)==6 and set(ready)-set(full)-set(scope)==set(add)
 assert set(add)=={x['编号']for x in records('review-104')if x['分类']=='A'}
 for k,x in (scope|add).items():
  assert ready[k]['存本SHA256']==x['选本SHA256'] and x['非空白字符']==ready[k]['非空白字符']
  assert x['作品']==ready[k]['作品'] and x['署名']==ready[k]['署名']
  if private:
   f=private/'cloud'/x.get('核稿批次','104')/k/'02 整理正文.txt'
   assert sha(f.read_bytes())==x['选本SHA256']
 for group,parts,chars in [(add,22,3176),(scope|add,216,273649)]:
  assert sum(int(x['正文分件'])for x in group.values())==parts
  assert sum(int(x['非空白字符'])for x in group.values())==chars
 print('第104批末837项，760份公开选本，77项216件仅公开书目。', '已核77份存稿指纹。'if private else '')
 assert '1452696488'in wiki('元老院的黑历史')[9]
 assert '真红骑士'in wiki('“帝国词典”里的一些名词')[36] and 'plhsj'in wiki('澳髡乱明录')[128]
 for i,p,k in [(133626,402,'S0871'),(4199,10560,'S0872'),(552996,38,'S0873')]:assert title(n(i),p,add[k]['署名'])
 for i,req,res,r2,s2 in [(697349,344,364,328,346),(698606,2810,2920,2704,2812),(704779,328,360,292,320)]:
  assert same(i,req,req,r2,r2) and same(i,res,res,s2,s2)
  assert '临高启明WIKI'in n(i)[req-1]
 if '--byline'in sys.argv:
  hits=list(traced(north,nr,who((scope|add).values())))
  assert [(r[0],r[3],r[6])for r in hits]==[('697349','344','364'),('698606','2810','2920'),('704779','328','360')],hits
  print('三处跨楼问答复验通过。')
 assert title(n(39277),3018,'平成球圣') and '改了一下'in n(39277)[3021]
 assert title(n(33411),10,'平成球圣') and '平氏还乡团'in n(33411)[3]
 revised=section(n(39277),3024,3140)
 assert revised==section(m(39277),2648,2764)==section(old(39277),5066,5188)
 assert len(revised)==9466 and revised==section(public('text/2247/manuscript.txt').splitlines(),3,125)
 assert sum(bool(s.strip())for s in n(39277)[3023:3140])==59
 y=n(33411)[11].split('**平家还乡团**')[1].split('**前传')[0]
 raw0=norm(y);wiki2360=wiki('平氏还乡团·追加前传东南亚参谋贸易篇')
 assert len(raw0)==7341 and raw0==section(old(33411),24,217) and same(33411,12,12,12,12)
 stripped=norm(y.replace('**澳洲任天堂**','').replace('**平户行**',''))
 assert stripped==norm(''.join(wiki2360[36:63]+wiki2360[69:96]+wiki2360[102:139])) and len(stripped)==7333
 pro=section(n(33411),14,32)
 assert len(pro)==1987 and pro==section(wiki2360,148,166)==section(old(33411),228,246)==section(m(33411),14,32)
 if private:
  f=next((private/'library').glob('*续校/未完或缺文/2360 */02*txt'))
  assert sha(f.read_bytes())==idx(records('catalog'))['2360']['存本SHA256']
  lines=f.read_text(encoding='utf-8-sig').splitlines()
  assert raw0==section(lines,3,93) and pro==section(lines,97,115)
 assert '1593451391'in n(613300)[361]and '3697039630'in n(613300)[1647]
 for i,j,k,frag in [(590362,132,126,'贴吧'),(571544,1312,1156,'543288'),(543288,8072,7084,'3697039630'),(543288,8688,7628,'支线'),(543288,8834,7762,'待续'),(543288,8836,7764,'3852190450'),(543288,8900,7820,'提交'),(543288,8946,7862,'维基'),(543288,8998,7906,'公众号'),(678140,114,114,'设定的格子裙俱乐部')]:
  assert frag in n(i)[j-1] and same(i,j,j,k,k)
 assert title(n(543288),8840,'心慈手软谢列平')and same(543288,8852,8860,7778,7786)
 for r in (first,wr):
  base='hugo/content/2021/'
  assert 'author: 原子光谱'in read(book,r,base+'_index.md').splitlines()[:6]
  for i in range(1,7):assert 'author: Gaius'in read(book,r,base+f'{i:04}.md').splitlines()[:6]
 assert not git(book,'ls-tree','-r','--name-only',change,'--',base)
 assert title(n(721244),1688,'赵学浩') and title(n(702436),86,'汉家天子使')
 assert same(721244,1698,1698,1696,1696) and section(n(721244),1698,1698)==section(old(721244),1862,1862)
 assert same(702436,88,96,84,92) and section(n(702436),88,96)==section(old(702436),117,125)
 assert old(702436)[124].count('&nbsp;')==6
 print('平家还乡团、逐浪者、澳宋规划工作会议、旧卷署名及两则回帖三本定位复验通过。')
if __name__=='__main__':
 args=[Path(p)for p in sys.argv[1:]if p!='--byline']
 if len(args)not in (4,5)or not __debug__:raise SystemExit('python3 -B check-rights-105.py 原书库 北朝库 同源镜像 补遗库 [授权存档] [--byline]')
 check(*args)
