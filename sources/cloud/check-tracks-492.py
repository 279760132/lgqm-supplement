"""复验四个续稿定位、访问及题名查据。参数私库 公库。--corpus 另接旧库和第488批末两份一行一件的归一文本索引。"""
import csv,io,json,hashlib,sys,re,unicodedata,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('需要启用断言')
V,P=map(Path,sys.argv[1:3]);C=P/'sources/cloud';make='--make'in sys.argv
D=Path('tracks489')if make else V/'cloud/492';w=D if make else C
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def save(n,h,rows):
 f=w/(n+'-492.csv')
 b=io.StringIO();t=csv.writer(b,lineterminator='\n');t.writerow(h.split());t.writerows(rows);x=b.getvalue().encode('utf-8-sig')
 if make:f.write_bytes(x)
 else:assert f.read_bytes()==x,n
def rows(k):return list(csv.DictReader((C/(k+'.csv')).open(encoding='utf-8-sig')))
catalog={x['编号']:x for x in rows('catalog')}
keys={'S0052':'206','S0005':'200','S0005-301':'344','S0515':'142'}
edges=[];target={}
for k,n in keys.items():
 path=V/'cloud'/n/k
 b=(path/'02 整理正文.txt').read_bytes()
 assert sha(b)==catalog[k]['存本SHA256']
 c=[r for r in rows('chapters-'+n)if r['编号']==k]
 assert b==b''.join((path/f'分章/{i:03}.txt').read_bytes()for i in range(1,len(c)+1))
 t=norm(b.decode());left=k=='S0005-301';x=t[:1250]if left else t[-1250:];target[k]=x
 i=0 if left else len(t)-1250
 edges.append([k,n,catalog[k]['作品'],len(c),len(t),i+1,i+1250,sha(x.encode()),sha(b),c[0 if left else -1]['来源']])
save('join','编号 母批 题名 分件数 归一长度 归一起 归一止 取样SHA256 母稿SHA256 来源',edges)
assert [r[3]for r in edges]==[4,6,1,38]
# 仅存检索命中位置和指纹
tests=[('S0553','名额上','上学'),('2580','名额上','棋手人数上限'),('2869','名额上','分配'),('2316','罗雨','较长姓名的开头'),('2536','余则成','石翁线索'),('S0050','谢梦桥','丙子大战中的骑兵')]
hits=[]
for k,t,role in tests:
 f=C/'text'/k/'manuscript.txt' if k not in ('2316','2536')else V/'cloud'/('100'if k=='2316'else '188')/k/'02 整理正文.txt'
 b=f.read_bytes();assert catalog[k]['存本SHA256']==sha(b)
 s=norm(b.decode());hits.append([k,catalog[k]['作品'],t,s.count(t),s.index(t)+1,role,sha(b)])
save('false-title','编号 作品 词 次数 首个归一位置 上下文 母稿SHA256',hits)
rr=[]
for i in range(12):
 b=(D/f'records/{i}.json').read_bytes();a=json.loads(b);r=a['response'];k=a['k']
 assert r['url']==a['u'] and not r['archived_snapshots']
 assert k==('S0515'if i<5 else 'S0052'if i<9 else 'S0005')
 reason=r.get('error',{}).get('code','未返回快照')
 assert reason==('timeout'if i==2 else '未返回快照')
 rr.append([k,i,a['u'],a['time'],r['timestamp'],reason,sha(b)])
save('receipts','编号 序 地址 检查时刻 目标日期 结果 SHA256',rr)
links=[]
for i in range(4):
 b=(D/f'raw/{i}.json').read_bytes();x=json.loads(b);assert not x['urls']
 links.append([i,x['query'].split(' -repo:')[0],'排除项目公私两库，取前20项',0,sha(b)])
save('tracks-search','序 GitHub检索词 限定 返回数 记录SHA256',links)
access=[]
for line,note in zip((D/'status').read_text().splitlines(),['站点规则禁止ChatGPT-User取帖','验证拦截，未访问正文','仅复查规则，未据此认定帖子可取','通道拒绝，未取得规则','规则限制帖子页，未取帖','通用规则限制文章页'],strict=True):
 a=line.split();code=a[1] if a[1].isdigit()else '403'
 h=''
 if len(a)==4 and code=='403':h=a[-1]
 elif len(a)==4:
  h=sha((D/'raw'/(a[0]+'.txt')).read_bytes());assert h==a[-1]
 access.append(['https://'+a[0]+'/robots.txt',code,note,h])
save('platforms','地址 HTTP 记录 规则或响应SHA256',access)
if '--corpus'in sys.argv:
 for ix,f in enumerate(map(Path,sys.argv[sys.argv.index('--corpus')+1:][:2])):
  assert sha(f.read_bytes())==(D/'corpus.sha').read_text().splitlines()[ix]
  assert sum(1 for _ in f.open())==[15582,1646][ix]
  import tempfile
  with tempfile.TemporaryDirectory()as tmp:
   d=Path(tmp);(d/'reference').symlink_to(f.resolve())
   (d/'target').write_text(''.join(k+'\t'+x+'\n'for k,x in target.items()))
   subprocess.run(['g++','-std=c++17','-O2',D/'compare.cpp','-o',d/'match'],check=True)
   found=subprocess.check_output([d/'match'],cwd=d).decode().splitlines()
   assert sorted(found)==(sorted(f"{r[0]}\t{r[0]}\t0\t{r[5]-1}\t1250"for r in edges)if ix else [])
print('492 接续处四段、近题六篇、查档十二次与六站规则核合')
