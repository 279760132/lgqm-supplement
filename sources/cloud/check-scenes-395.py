"""给出私存库、公库路径。以394批末为截止，复算章节时间差、叙事接点及同名命中。"""
from pathlib import Path
import csv,datetime as dt,hashlib,io,json,re,runpy,sys
if not __debug__:raise SystemExit('请启用断言')
v,p=map(Path,sys.argv[1:]);c=p/'sources/cloud';d=Path(__file__).parent
build=__name__=='__assemble__'
src=d/'raw'if build else v/'cloud/395'
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(n,head,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(head.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=d/(n+'-395.csv')
 if build:f.write_bytes(b)
 assert f.read_bytes()==b,n
rr=[]
for host,code,label in [('lgqmonline.top',200,'规则禁止ChatGPT-User全站取帖'),('lgqm.huijiwiki.com',403,'验证页'),('tieba.baidu.com',200,'站点规则页可读'),('mp.weixin.qq.com',403,'连接通道拒绝，未达文章页'),('caho.ringoer.com',503,'服务不可用'),('zhuanlan.zhihu.com',200,'通用规则禁止文章路径'),('tieba.baidu.com/p/3896533911',403,'返回验证页，未重试')]:
 f=src/(host+'.txt'if '/'not in host else '3896533911.html')
 if host=='mp.weixin.qq.com':
  assert 'Tunnel connection failed: 403'in(src/'robots395.log').read_text();h=''
 else:
  if code==403 and not build:
   h=next(x['响应SHA256']for x in read(d/'access-395.csv')if host in x['地址'] and x['HTTP']=='403')
   assert len(h)==64
   rr.append(['https://'+host+('/robots.txt'if '/'not in host else ''),code,label,h])
   continue
  if code==403:f=d/'receipts'/f.name
  b=f.read_bytes();h=sha(b)
  if host=='lgqmonline.top':assert b'User-agent: ChatGPT-User\nDisallow: /'in b
  if host=='lgqm.huijiwiki.com':assert b'Just a moment'in b
  if '/'in host:assert '验证'.encode()in b
 rr.append(['https://'+host+('/robots.txt'if '/'not in host else ''),code,label,h])
emit('access','地址 HTTP 处理 响应SHA256',rr)
rr=json.loads((src/'search.json').read_text())
assert len(rr)==7 and all(n==0 and not r for q,n,r in rr)
emit('search','检索式 返回数 范围',[[q,n,'GitHub默认分支检索，最多20项']for q,n,r in rr])
rr=[];terms={'S0032':['秦金莲','刘满仓','刘树成'],'S0079':['吴继豪','吴绍坤','郑潮生','合记杂货铺']}
for r in read(c/'chapters-038.csv'):
 k=r['编号']
 if k not in terms:continue
 i=int(r['顺序']);p0=v/'cloud/038'/k;pid=r['来源'].split('#pid')[-1]
 old,=p0.glob(f'对照/官坛{pid}-{i}.txt')
 f=(p0/f'分章/{i:03}.txt').read_bytes();b=old.read_bytes()
 assert sha(f)==r['SHA256'] and (f==b or f==b+b'\n')
 post,=[x for x in read(c/'deng-posts-393.csv')if x['发文号']==pid]
 assert post['十四辑SHA256']==sha(b)
 lab=r['分件名'];diff=''
 if k=='S0032':
  t=dt.datetime.strptime(re.search(r'2026\.\d+\.\d+',lab)[0],'%Y.%m.%d')
  j=dt.datetime.strptime(post['发文时间'],'%Y-%m-%d %H:%M:%S')
  diff=(t.date()-j.date()).days
 counts='、'.join(t+'×'+str(f.decode().count(t))for t in terms[k]if t in f.decode())
 rr.append([k,i,lab,pid,post['发文时间'],diff,len(f)-len(b),r['起行'],r['止行'],counts,r['来源']])
assert [x[5]for x in rr[:7]]==[1,1,0,0,0,0,-1]and sum(x[6]for x in rr)==15
emit('clock','编号 件次 章题 发文号 存档发文时间 题日减发文日天数 末尾增加LF数 起行 止行 人物与店名 来源',rr)
book=(v/'cloud/038/S0079/02 整理正文.txt').read_bytes().splitlines(True)
rr=[]
for i,t in [(451,'肥波'),(465,'吴绍坤'),(489,'陈惠敏'),(499,'往事'),(501,'吴继豪'),(533,'同乡会馆'),(553,'波哥'),(567,'街上'),(569,'肥波'),(583,'郑理事')]:
 s=book[i-1];assert t.encode()in s,(i,t)
 z,=[r for r in read(c/'chapters-038.csv') if r['编号']=='S0079'and int(r['起行'])<=i<=int(r['止行'])]
 rr.append(['S0079',z['顺序'],i,i-int(z['起行'])+1,t,sha(s),z['来源']])
assert '陈惠敏'not in (v/'cloud/038/S0079/附录/003.txt').read_text()
emit('scenes','编号 件次 整稿行 分件行 定位词 行SHA256 来源',rr)
mod=runpy.run_path(str(c/'check-corpus-389.py'))
ref=[(x['编号'],x['存本SHA256'])for x in read(c/'corpus-389.csv')if x['范围']=='全件']
ref.extend((x['编号'],x['整理SHA256'])for n in [390,394]for x in read(c/f'editions-{n}.csv'))
chap=[x for x in read(c/'chapters.csv')if x['编号']=='S0631']
rr=[];n=0
for k,i,h,m,b in mod['entries'](v,c,ref,chap):
 t=mod['norm'](b.decode('utf-8-sig'));n+=1
 for key,words in terms.items():
  for word in words:
   if word in t:rr.append([key,word,k,i,t.count(word),h])
assert n==1610 and len(rr)==7 and all(x[0]==x[2]for x in rr),rr
emit('characters','待查号 检索词 命中号 范围 命中次数 存本SHA256',rr)
print('395 核17件日期与行界、10处叙事接点、1610个对照单位、七组检索及七处访问')
