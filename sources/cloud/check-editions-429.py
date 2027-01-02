"""比对目录、存稿、北朝分段。参数为补遗根、私存根和北朝备份根。"""
from pathlib import Path
import csv,io,json,hashlib,sys,html,re,subprocess
if not __debug__:raise SystemExit('请启用断言')
p,v,b=map(Path,sys.argv[1:]);c=p/'sources/cloud';make=__name__=='__assemble__'
d=Path('study429')if make else c
q=(d if make else v/'cloud/429')/'records'
def sha(x):return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()
def norm(t):return ''.join(i for i in t if i.isalnum())
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def emit(name,keys,ls):
 f=d/(name+'-429.csv');s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(keys.split());w.writerows(ls)
 z=s.getvalue().encode('utf-8-sig')
 if make:f.write_bytes(z)
 assert z==f.read_bytes()
 print(name,len(ls))
links=[]
for i,k in enumerate(['S0230','S0679','S0857','S0230','S0230','S0529','S0529']):
 raw=(q/f'{i}.json').read_bytes();z=json.loads(raw);a=z['response']
 assert z['k']==k and z['u']==a['url'] and not a.get('error')and not a['archived_snapshots']
 links.append([k,i,z['u'],z['time'],a['timestamp'],'未返回快照',sha(raw)])
emit('receipts','编号 查询号 查档地址 查询时间 目标日期 结果 回执SHA256',links)
g=json.loads((q/'search.json').read_text())
assert [len(r['links'])for r in g]==[0,0,0,0,2,5]
assert {Path(a).stem for a in g[4]['links']}=={'675445'}
assert {Path(a).stem for a in g[5]['links']}=={'753128','707639','6be9c0f3b0864d3731dec3c1a5dede50'}
emit('search','编号 检索式 条数 来源 核查',[[k,r['query'],len(r['links']),' '.join(r['links']),why]for k,r,why in zip(['S0230','S0230','S0909','S0909','S0679','S0857'],g,['未命中']*4+['北朝课文集及镜像','两则目录及镜像，另有同名影视剧讨论'])])
book={x['编号']:x for x in rows(c/'text/index.csv')}
ref='af6ed0c08798195d13428e3b514c3dc3eca60deb'
def get(repo,rev,f):return subprocess.check_output(['git','-C',repo,'show',rev+':'+f])
def body(k):
 x=(c/'text'/k/'manuscript.txt').read_bytes()
 assert sha(x)==book[k]['选本SHA256']
 return x
src=(v/'cloud/135/directory.tmp').read_text()
mids={229:'2559',292:'2878',847:'S0856',871:'2648',944:'2182',1127:'2262',1204:'2737',1308:'S0909',1375:'S0718',1420:'2006',1423:'2022'}
arr=[];names={};work=[]
for m in re.finditer(r'(?is)<tr\b[^>]*>.*?</tr>',src):
 x=[' '.join(re.sub('<[^>]*>','',html.unescape(j)).split())for j in re.findall(r'(?is)<td\b[^>]*>(.*?)</td>',m[0])]
 if not x or not x[0].isdigit()or int(x[0])not in mids:continue
 i=int(x[0]);k=mids[i];names[i]=x
 arr.append([i,k,x[1],x[2],x[5],x[6],x[7],x[9],src[:m.start()].count('\n')+1,sha(m[0])])
assert len(arr)==11 and names[1127][5]==names[1308][5]=='2018-02-15'and names[1308][6]=='2018-03-15'
emit('byline','目录序号 对照号 题名 目录署名 首发 更新 完结栏 原字数栏 目录起行 原行块SHA256',arr)
for k in ['2006','2022','2559','2648','2878','S0718','S0718-03','2262','2737']:
 if k in ['2006','2022']:
  files=sorted(f for f in (p/'content'/k).glob('*.md')if f.stem[0].isdigit())
  raw=[get(p,ref,str(f.relative_to(p)))for f in files]
  url='../../content/'+k+'/README.md'
 else:raw=[body(k)];url='text/'+k+'/README.md'
 z=''.join(norm(x.decode())for x in raw)
 hits=[z.count(w)for w in ['圣历负一年','圣历前一年','临高家书','海外驻军家书','吴南海的妹子']]
 assert not any(hits[:3]+hits[4:])
 work.append([k,len(raw),len(z),sha(z),*hits,url])
emit('coauthor','编号 文件数 归一字符 归一SHA256 圣历负一年 圣历前一年 临高家书 海外驻军家书 吴南海的妹子 存件',work)
ann=(v/'cloud/025/S0718/附录/003.txt').read_text().splitlines()
piece=(c/'text/S0718-03/chapters/008.txt').read_text()
assert norm(''.join(ann[18:57]))==norm(piece) and '1667'in piece.splitlines()[0]
assert sha(piece)=='0c199a67f0798dea020eae7825e42acb082e1836122757af84457cd49e2723cf'
out=[]
north='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
for k,t,j,e,file,offset in [('S0679',675445,134,146,'2182/chapters/003.txt',3),('S0857',697671,18,32,'S0856/manuscript.txt',1)]:
 a=get(b,north,f'content/beichao/{t}.md').decode().splitlines()
 f=c/'text'/file;ls=f.read_text().splitlines()
 for i in range(j,e+1,2):
  ln=offset+i-j;y=a[i-1].strip();assert y==ls[ln-1]
  out.append([k,t,i,file,ln,len(''.join(y.split())),sha(y),f'https://github.com/lzjluzijie/beichao/blob/{north}/content/beichao/{t}.md#L{i}'])
assert [sum(x[5]for x in out if x[0]==k)for k in ['S0679','S0857']]==[735,447]
emit('pair-lines','编号 北朝帖 原行 公库文件 选本行 非空白字符 去首尾空白行SHA256 来源',out)
