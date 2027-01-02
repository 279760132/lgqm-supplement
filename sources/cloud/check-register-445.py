"""python3 check-register-445.py 公库 私档 只读书库 北朝 另排版库"""
from pathlib import Path
import json,sys,subprocess,hashlib,re,csv,io
if not __debug__:raise SystemExit('需要启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def raw(repo,rev,path):return subprocess.check_output(['git','-C',repo,'show',rev+':'+path])
def build(p,v,o,n,m,d,make=False):
 def emit(f,b):
  if make:(d/f).parent.mkdir(exist_ok=True,parents=True);(d/f).write_bytes(b)
  assert (d/f).read_bytes()==b,f
  if not make and f.endswith('-445.csv'):assert (p/'sources/cloud'/f).read_bytes()==b
 def table(f,h,rows):
  a=io.StringIO();w=csv.writer(a,lineterminator='\n');w.writerow(h.split());w.writerows(rows);emit(f+'-445.csv',a.getvalue().encode('utf-8-sig'))
 a=list(csv.DictReader((p/'sources/parts.csv').open(encoding='utf-8-sig')))
 out=[];cid=set();pos={}
 for k,j in [('S0001',183),('S0004',64),('S0008',70)]:
  x=[(i,r)for i,r in enumerate(a,2)if r['编号']==k and r['类型']=='分章或分帖']
  assert len(x)==j;last=0
  for num,(i,r) in enumerate(x,1):
   u=r['定位'];q=int(u.split('&cid=')[-1]);assert q not in cid and q>last and int(r['序号'])==num
   pos[k,num]=u;cid.add(q)
   out.append([k,i,num,r['题名'],q,'首项'if not last else'顺接'if q==last+1 else'与前项编号不连续',u])
   last=q
 assert len(cid)==317 and sum('不连续'in x[5]for x in out)==10
 table('entry','编号 分帖表行 目录顺序 题录 章节ID 站点编号关系 公开定位',out)
 r=[]
 for i in range(16):
  b=(d/f'records/{i}.json').read_bytes();x=json.loads(b);z=x['response'];u=x['u']
  assert u==z['url'] and z['timestamp']=='20261231'and z['archived_snapshots']=={}
  if i>=10:
   k,j=[('S0001',182),('S0001',183),('S0004',43),('S0004',64),('S0008',2),('S0008',70)][i-10]
   assert x['k']==k and u==pos[k,j]
  r.append([x['k'],i,u,x['time'],z['timestamp'],'本次未返回快照',sha(b)])
 table('receipts','编号 查询号 查询网址 查询时间 目标日期 结果 回执SHA256',r)
 results=json.loads((d/'queries.json').read_bytes());assert len(results)==17
 seen=set();out=[]
 for k,q,num,urls in results:
  assert 0<=len(urls)<=num<=25
  for u in urls:
   repo,rev,path=re.fullmatch(r'https://github.com/lzjluzijie/(beichao|lgqm-sjk)/blob/([a-f0-9]{40})/(.+)',u).groups()
   data=raw(n if repo=='beichao'else m,rev,path)
   assert all(w in data.decode() for w in re.findall('"([^"]+)"',q)),q
   seen.add(u)
  out.append([k,q,num,len(urls),'、'.join(urls)or'本次返回未见项目外匹配'])
 table('search','编号 检索词 返回文件数 项目外文件数 项目外位置',out)
 print('项目外去重文件',len(seen))
 A=raw(n,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','content/beichao/16956.md').decode().splitlines()
 B=raw(m,'d739be8b7104ac65f39880cc9f0e01a2737dcb7a','content/9025/016956.md').decode().splitlines()
 W=raw(o,'a4f7b3385a6ddd115abd1633f8e205a67c60076f','data/wikitext/抗髡义士传.txt').decode().splitlines()
 clean=lambda x:re.sub(r'\s','',x.replace('\\*','*'))
 z=[];rows=[]
 for i,j,h in [(74,72,62),(76,74,64),(78,76,66),(80,78,68),(82,80,70),(84,82,72),(336,310,109),(338,312,111),(340,314,113),(342,316,115),(344,318,117)]:
  x=clean(A[i-1]);assert x==clean(B[j-1])==clean(W[h-1]+(W[118]if i==344 else''))
  rows.append(['2434',2 if i<90 else 3,i,j,h if i!=344 else '117、119',len(x),sha(x.encode()),x.count('“'),x.count('”'),x.count('‘'),x.count('’')])
  if i<90:z.append(A[i-1].strip().replace('\\*','*'))
 table('heroes','编号 题次 北朝行 另排本行 集本行 非空白字 去空白SHA256 双开 双闭 单开 单闭',rows)
 assert A[93].startswith('>')and A[235].startswith('>') and all('泉国公***' in clean(A[i-1])for i in [74,94,236])
 assert '崇祯XX年'in A[339] and '髡酋XXX'in A[343]
 s='\n\n'.join(z)+'\n';b=s
 changes=[(78,'号曰恢复”','号曰“恢复”','有称号末引及号曰，补开引'),(80,'何执之坚也?’’','何执之坚也?”','同帖282原典至此换说话者，按该问句开引配对')]
 for i,x,y,_ in changes:assert b.count(x)==1;b=b.replace(x,y)
 assert b.count('“')==b.count('”') and b.count('‘')==b.count('’')
 for i,x,y,_ in changes[::-1]:assert b.count(y)==1;b=b.replace(y,x)
 assert b==s
 for i,x,y,_ in changes:b=b.replace(x,y)
 table('net-edits','编号 北朝行 原字 校样 依据 原件SHA256 校样SHA256',[['2434',*r,sha(s.encode()),sha(b.encode())]for r in changes])
 emit('对照/2434/第二题存本.txt',s.encode());emit('对照/2434/第二题标点校样.txt',b.encode())
 print('445 核合317条目录、16次查档、17组搜索、11段三本对照、两处引号逆校')
if __name__=='__main__':
 p,v,o,n,m=map(Path,sys.argv[1:]);build(p,v,o,n,m,v/'cloud/445')
