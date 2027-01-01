"""第117批 S0722。只核对公开题录及可选的授权存档。无需访问网页。"""
import csv,hashlib,html,io,re,subprocess,sys,unicodedata
from pathlib import Path
from collections import Counter
KEY='S0722'
TITLE='一场针对凤凰山庄乃至澳宋国家的黑公关狂欢'
ZH='https://zhuanlan.zhihu.com/p/95781642'
SNAP='https://web.archive.org/web/20211202203644/'+ZH
GIT='000c8e44d7a33675ebce2871e993cff6d5348d55'
FINAL='987514964e553773ecc58e83a010d8a8835df39f'
PUB='2c461ac1ae23d2edb38be3c828b4105c526c4980'
ART='f8f10386378a892dc349e90d861ae0b07ada091c9772ee8bb0d11f34b91da3fe'
SOURCE='87a089a6d70fbe15197828c91970231d5217d1324f0cfe00f2bc118245c06add'
MAIN='8da427f139f7ba400a008305f3288092c91ae1b3f1f47685ad370df455659fbc'
PRIV='61e850700a1da4edab713ccaaefb560c6a9282c7'
TERMS=['黑公关','凤凰山庄','张好古','真理办公室','西华','贾乐','95781642']
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def git(repo,rev,path):return subprocess.check_output(['git','-C',repo,'show',rev+':'+path])
def table(rows):
 out=io.StringIO();csv.writer(out,lineterminator='\n').writerows(rows)
 return out.getvalue().encode()
def build(zh,art=None):
 b=git(zh,GIT,TITLE+'.md')
 assert sha(b)==SOURCE and b==git(zh,FINAL,TITLE+'.md')
 t=['']+b.decode().splitlines()
 assert len(t)==100 and t[1].endswith(ZH) and t[3]==TITLE
 readme=git(zh,FINAL,'README.md').decode().splitlines()
 assert '模仿2019年12月5日' in readme[2] and '2649863137'in readme[10]
 assert '95545109'in readme[16]
 src=[(i,t[i].strip()) for i in range(5,100)if t[i].strip()]
 assert len(src)==46 and src[-1][0]==99 and '张好古'in t[99]and'真理办公室'in t[99]
 s=[TITLE]+[p for i,p in src]
 s[-1]=s[-1].replace('张好古 来源','张好古'+' '*22+'来源')
 full=('\n\n'.join(s)+'\n').encode()
 assert sha(full)==MAIN and len(''.join(full.decode().split()))==3312
 assert max(Counter(norm(v)for v in s).values())==1
 for p in s:
  stack=[]
  for c in p:
   if c in '“‘（《':stack.append(c)
   if c in '”’）》':assert stack and stack.pop()==dict(zip('”’）》','“‘（《'))[c]
  assert not stack
 assert not re.search(r'[�□*]|https?://|未完待续',full.decode())
 files={'00 存本.txt':full,'02 整理正文.txt':full,'分章/001.txt':full,'原件/同题转存.md':b}
 if art is None:return files,None
 assert sha(art)==ART
 q=art.decode()
 assert not re.search(r'(?i)https?:|cookie|token|password|session|script|href',q)
 ps=list(re.finditer(r'<p (?:data-pid="([A-Za-z0-9_\-]+)"|class="ztext-empty-paragraph")>(.*?)</p>',q))
 assert len(ps)==48 and ''.join(p[0]for p in ps)==q
 assert [i for i,p in enumerate(ps,1)if not p[1]]==[8,46]
 ids=set();bold=[];out=[];changes=[]
 rows=[['编号','原帖段序','原段标识','加粗','转存行','整理行','原段SHA256','转存段SHA256','处理']]
 for i,p in enumerate(ps,1):
  if not p[1]:assert p[2]=='<br/>';continue
  assert p[1]not in ids;ids.add(p[1])
  if '<b>'in p[2]:bold.append(i)
  x=html.unescape(re.sub(r'<[^>]+>','',p[2])).strip()
  l,y=src[len(out)]
  assert ''.join(x.split())==''.join(y.split())
  if x!=y:changes.append((i,l,len(x)-len(y)))
  out.append(x)
  rows.append([KEY,i,p[1],'是'if i in bold else '否',l,2*len(out)+1,sha(x.encode()),sha(y.encode()),'拟署保留原帖空格'if x!=y else '同文'])
 assert len(ids)==46 and bold==[9,13,18,28,32,35,38,40]
 assert changes==[(48,99,21)] and out[-1]==s[-1]
 files['原件/原帖正文片段.html']=art
 files['对照/逐段.csv']=table(rows)
 return files,rows
def verify(pub,zh,archive=None,private=None):
 def rows(name):return list(csv.DictReader(io.StringIO(git(pub,PUB,name).decode('utf-8-sig'))))
 link,=[r for r in rows('sources/links.csv')if r['编号']==KEY]
 assert link['作品']==TITLE and link['署名或账号']=='赵学浩' and '2019-12-06'in link['依据']and'完结'in link['依据']
 prod={r['编号']:r for r in rows('production/list.csv')}
 assert prod[KEY]['作品']==TITLE and prod['2621']['制作范围']=='全书 34P'
 assert 'P88–90'in prod['S0631']['制作范围']
 files,index=build(zh,(archive/'原件/原帖正文片段.html').read_bytes() if archive else None)
 if archive:
  for p,b in files.items():assert (archive/p).read_bytes()==b,p
  assert table(index)==Path(__file__).with_name('fenghuang-paragraphs-117.csv').read_bytes()
 a=norm(files['02 整理正文.txt'].decode());grams={a[i:i+15]for i in range(len(a)-14)}
 def check(b):
  y=norm(b.decode('utf-8-sig'));assert not any(y[i:i+15]in grams for i in range(len(y)-14))
 for k in 'S0162 2201 2243 2803 2567 2303 2042 2273 N0041 N0049 2477 S0806 N0084 2924'.split():
  check(git(pub,PUB,'sources/cloud/text/'+k+'/manuscript.txt'))
 if private:
  def read(name):return list(csv.DictReader(io.StringIO(git(private,PRIV,'records/audio/'+name+'.csv').decode('utf-8-sig'))))
  tabs={t:read(t)for t in ('全书总表','公开稿件','逐集视频','底稿对照','八部制作清单','八部备份核验')}
  video=tabs['逐集视频']
  assert not any(x in str(tabs)for x in TERMS+[MAIN])
  assert [(r['卷号'],r['分P'])for r in video if '太平洋上的满天星'in r['标题']]==[('2013',str(i))for i in (88,89,90)]
  ryukyu=[r for r in tabs['八部制作清单']if r['卷号']=='2621']
  assert len(ryukyu)==34 and all(r['作者']=='赵学浩' for r in ryukyu)
  assert '2621'in git(private,PRIV,'records/audio/投稿记录.json').decode()
  for k,batch in [('S0879','105'),('S0885','111'),('S0886','111')]:
   check(git(private,PRIV,f'cloud/{batch}/{k}/02 整理正文.txt'))
  paths=list((private/'library/临高启明同人底稿总集/原卷与补遗/2013 蓬莱（美洲）纪事').rglob('*.txt'))
  assert len(paths)==107
  paths.append(private/'library/临高启明同人底稿总集/历史底稿/26xx/2621 琉球之风.txt')
  for p in paths:
   check(p.read_bytes())
 print('S0722 题录及整稿 3312 字通过。', '两版46段及分章通过。' if archive else '', '项目六表与两卷复核通过。'if private else '')
if __name__=='__main__':
 if len(sys.argv)not in (3,4,5):sys.exit('用法：python3 check-fenghuang-117.py 补遗库 ZhihuPRJoke本地库 [S0722目录 [授权存档库]]')
 verify(*map(Path,sys.argv[1:]))
