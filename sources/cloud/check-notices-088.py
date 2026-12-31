"""只读核对公开旧页图位、受众声明及087批书目。可选用经授权的四份存稿核对。"""
import csv,re,hashlib,sys,subprocess
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote
HERE=Path(__file__).resolve().parent
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
wr='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
pr='41195c73cf7827709ed158cf068688ea7368b338'
def sha(t):return hashlib.sha256(t.encode()).hexdigest()
def norm(t):return ''.join(x for x in t if x.isalnum()).casefold()
def git(repo,*args):
 return subprocess.check_output(['git','-C',repo,*args])
@lru_cache(None)
def ls(repo,rev,name):
 return git(repo,'show',rev+':'+name).decode('utf-8-sig').splitlines()
pages={'2625':['田亮率53士兵救杜雯'],'2654':['盐场制镁砂'],'2144':['五百废的末日'],'2804':['赵贵的新生活','赵贵的新生活二']}
links={'2625':[(19,19)],'2654':[(33,33),(57,57)],'2144':[],'2804':[(i,i+2 if i in (183,233)else i)for i in (13,21,29,59,157,159,161,163,171,175,177,183,187,201,203,213,215,233,239,249,253,255,313)]}
def raw(book,t):return ls(book,wr,'data/wikitext/'+t+'.txt')
def figures(book,sel):
 for k,ts in pages.items():
  mapped=iter(links[k])
  if sel:assert len(re.findall('〔图注', '\n'.join(sel[k])))==len(links[k])
  for t in ts:
   a=raw(book,t)
   for i,l in enumerate(a,1):
    if i<=20 or not re.match(r'\[\[(?:Image|File):',l,re.I):continue
    j=i
    while ']]'not in a[j-1]:j+=1
    text='\n'.join(a[i-1:j])+'\n';pic,_,tail=text.partition(']]')
    cap=re.sub(r'<[^>]+>|\x27','',pic.partition('thumb|')[2]).strip()
    if cap in ('','内容'):
     loc='';status='模板占位'if cap else'图注为空'
    else:
     x,y=next(mapped);loc=str(x) if x==y else f'{x}-{y}';status='有图注'
     if k=='2804'and i==257:
      assert cap==tail.strip();status='图注后原行复述'
     if sel:
      data='\n'.join(sel[k][x-1:y]);m=re.search('〔图注(.*?)〕',data,re.S)
      assert m and norm(m[1])==norm(cap)
      if status=='图注后原行复述':assert cap==data[m.end():].strip()
    yield [k,t,str(i),str(j),status,loc,sha(text),f'https://github.com/lzjluzijie/lgqm/blob/{wr}/data/wikitext/{quote(t)}.txt#L{i}-L{j}']
  assert next(mapped,None)is None
def run(book,north,pub,*files):
 def records(f):return {r['编号']:r for r in csv.DictReader(ls(pub,pr,f))}
 catalog=records('sources/cloud/catalog.csv');prod=records('production/list.csv')
 template='{{不当内容声明}}'
 hits=git(book,'grep','-l','-F',template,wr,'--','data/wikitext').splitlines()
 assert len(hits)==8
 for k,c in [('2319','A'),('2499','A'),('2625','H')]:
  assert catalog[k]['分类']==c and template in ''.join(raw(book,catalog[k]['作品'])[:2])
 assert prod['2625']['可开始制作']=='待核'
 n=ls(north,nr,'content/beichao/652460.md')
 assert n[2111].startswith('xuelindiao 于 ')and '本页面' in n[2127]and '阅览'in n[2133]
 assert all(prod['2625'][q]=='未见' for q in ['已生成音频','已制成视频','已上传B站'])
 sel={}
 for k,f in zip(pages,files):
  b=f.read_bytes();assert hashlib.sha256(b).hexdigest()==catalog[k]['存本SHA256']
  sel[k]=b.decode('utf-8-sig').splitlines()
 with (HERE/'notices-088.csv').open(encoding='utf-8-sig')as f:rows=list(csv.reader(f))[1:]
 assert rows==list(figures(book,sel))
 src=[s for s in raw(book,pages['2654'][0])[25:110]if s.strip()and not s.startswith('[[File:')]
 assert len(src)==33
 if sel:
  assert src==[s for s in sel['2654']if s.strip()and not s.startswith('〔图注')]
  assert raw(book,pages['2804'][0])[162]==sel['2804'][102]
 print('旧页模板8处，图位31处。'+('已核四稿指纹、26个图注和2654的33行文字。'if files else'公开模式未查存稿。'))
if __name__=='__main__':
 if not __debug__ or len(sys.argv)not in (4,8):sys.exit('python3 check-notices-088.py 原书库 北朝库 补遗库 [2625稿 2654稿 2144稿 2804稿]')
 run(*map(Path,sys.argv[1:]))
