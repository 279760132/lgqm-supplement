"""用北朝原发逐段核对《白山纵队》，保留两种人名写法。"""
import csv,gzip,hashlib,subprocess,json,re,html,sys,datetime
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def sha(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def read(p):
 with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def pack(z):return ('\n\n'.join(z)+'\n\n').encode()
def posts(v):
 s=re.sub(r'(?is)<blockquote\b.*?</blockquote>|<i class="pstatus".*?</i>','',v)
 return [x.strip() for x in html.unescape(re.sub('<[^>]*>','',s)).splitlines() if x.strip()]
def source(north,t):return subprocess.check_output(['git','-C',north,'show',N+':content/beichao/'+str(t)+'.md']).decode().splitlines()
def url(t,i,j):return f'https://github.com/lzjluzijie/beichao/blob/{N}/content/beichao/{t}.md#L{i}-L{j}'
def build(v,c,north,orig,post):
 prev=v/'cloud/018/2642'
 old=(prev/'02 整理正文.txt').read_bytes()
 assert sha(old)=='9f8d0df6b344e2ed8b4b1c7f13a8e864a86320962cf8f1c909e1024091b248a9'
 wiki=subprocess.check_output(['git','-C',orig,'show',W+':data/wikitext/白山纵队.txt'])
 assert wiki==(prev/'对照/旧页.txt').read_bytes()
 w=wiki.decode().splitlines()
 assert '未完结'in w[25] and '朱新城元老'in w[239]
 before=old.decode().splitlines();lines=source(north,759581)
 assert len(before)==172
 ch=[z for z in read(c/'chapters-018.csv')if z['编号']=='2642']
 chunks=[];choices=[]
 for i,(r,(a,j,z,pid))in enumerate(zip(ch,[(14,88,1,11890614),(214,282,14,11895799),(624,648,47,12083625)],strict=True),1):
  x=[s.strip()for s in lines[a-1:j:2]]
  assert r['来源']==url(759581,a,j) and r['分件名']==x[0]
  b=pack(x);f=(prev/f'分章/{i:03}.txt').read_bytes()
  assert sha(f)==r['SHA256'] and f.decode().replace('朱毛','朱新城')==b.decode()
  if post:
   body=post[759581][z-1]
   assert body['uid']==112428 and body['pid']==pid and posts(body['content'])==x
  chunks.append(b);r.update(SHA256=sha(b),非空白字符=str(size(b)))
 new=b''.join(chunks)
 assert new.decode().replace('朱新城元老','朱毛元老').encode()==old
 for i,j in zip([79,83,97,99,101,103,105],[124,128,142,144,146,148,150],strict=True):
  a=before[i-1];z=new.decode().splitlines()[i-1];m=i+137
  assert a==w[j-1] and z==lines[m-1] and z==a.replace('朱毛元老','朱新城元老')
  choices.append([2642,i,i-76,a.index('朱毛')+1,'朱毛','朱新城',j,m,11895799,sha(a.encode()),sha(z.encode()),url(759581,m,m)])
 assert size(new)==3695 and len(chunks)==3
 return choices,ch,chunks,new
def survey(path,north):
 topics={};items=[]
 for s in gzip.open(path):
  if b'112428'not in s:continue
  t=json.loads(s)
  for i,p in enumerate(t['posts'],1):
   if p['uid']!=112428:continue
   k=t['tid'];topics[k]=t['posts']
   d=datetime.datetime.strptime(p['post_time'],'%Y-%m-%d %H:%M:%S')
   items.append((d,k,p['pid'],i,p))
 assert len(items)==612 and len(topics)==117
 late=[x for x in sorted(items) if x[0]>datetime.datetime(2018,9,11,10,9,12)]
 assert len(late)==17 and len({x[1]for x in late})==8 and late[-1][2]==12931315
 assert {x[1]for x in items if x[3]==1}=={793666,759581,759321,759460}
 focus={11882704:'金五六先生，项目2828已制',11886207:'小传后问根据地',11886522:'征询建议，链接小传和本篇',11890614:'第一节',11895799:'第二节，以编辑后正文为准',11900183:'请读者提意见',12056758:'派系与政委制构思',12083625:'第三节',12096180:'谈动笔目的',12258791:'作者说明与构想分存',12259242:'仅承诺有空再更'}
 data=[];cache={}
 for d,t,pid,i,p in sorted(items):
  if pid not in focus and d<=datetime.datetime(2018,9,11,10,9,12):continue
  if t not in cache:cache[t]=source(north,t)
  rows=cache[t];where=[j+1 for j,x in enumerate(rows)if x.startswith('朱新城 于 '+p['post_time']+' 发表了')]
  assert len(where)==1,(pid,where)
  a,=where;end=next((j for j in range(a,len(rows))if rows[j].strip()=='---------'),len(rows))
  while not rows[end-1].strip():end-=1
  if pid==11886522:assert all(str(x)in p['content']for x in (759581,759321))
  if pid==12258791:assert '朱新城元老'in p['content'] and len(posts(p['content']))==4
  if pid not in focus:assert not re.search('李虎山|白山纵队|朴钟五|朱毛',''.join(posts(p['content'])))
  data.append([2642,t,pid,i,p['post_time'],a,end,sha(p['content'].encode()),focus.get(pid,'停更后另题发文，未接续本篇'),url(t,a,end)])
 assert len(data)==28
 return data,{759581:topics[759581]}
def main():
 v,c,n,o,path=map(Path,sys.argv[1:]);d=v/'cloud/319/2642'
 a,ps=survey(path,n);r,ch,parts,full=build(v,c,n,o,ps)
 for name,data in [('ridge-posts',a),('ridge-names',r)]:
  assert [list(map(str,line))for line in data]==[list(z.values())for z in read(c/f'{name}-319.csv')]
 assert (d/'02 整理正文.txt').read_bytes()==full
 assert ch==read(c/'chapters-319.csv')==read(d/'目录.csv')
 assert parts==[x.read_bytes() for x in sorted((d/'分章').glob('*.txt'))]
 for i in (1,14,47,70,72):
  x=ps[759581][i-1];assert (d/'原发'/f"{x['pid']}.html").read_bytes()==x['content'].encode()
 print('核同署612帖，17处停更后发言，第二节七处有据，三节',size(full),sha(full))
if __name__=='__main__':main()
