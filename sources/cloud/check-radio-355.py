from pathlib import Path
import html,json,gzip,csv,hashlib,subprocess,re,unicodedata
REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def count(v):return len(''.join(v.decode().split()))
def fields(rows):return [list(r.values())for r in rows]
def same(rows,reference):assert [list(map(str,z))for z in rows]==fields(reference)
def longest(s,y):
    # 二分寻找最长连续匹配，返回归一字符偏移，不输出正文。
    def match(m):
        if not m:return 0,0
        pos={}
        for i in range(len(s)-m+1):pos.setdefault(s[i:i+m],i)
        for j in range(len(y)-m+1):
            at=pos.get(y[j:j+m])
            if at is not None:return at,j
        return None
    top=min(len(s),len(y),16)
    if top==0:return 0,0,0
    lo=0
    while match(top):
        lo=top;top*=2
    while lo+1<top:
        mid=(lo+top)//2
        if match(mid):lo=mid
        else:top=mid
    a,b=match(lo)
    return a,b,lo
def project(body,private,CHILD):
    import collections,bisect
    lib=private/'library/临高启明同人底稿总集'
    archive=read(lib/'底稿索引.csv')
    s=norm(body.decode());bounds=[];total=0
    for u in body.decode().splitlines():
        total+=len(norm(u));bounds.append(total)
    assert total==len(s)
    hits={s[i:i+8]for i in range(len(s)-7)}
    stats=collections.defaultdict(lambda:[0,0,0,0])
    result=[]
    for r in archive:
        k=r['卷号'];stats[k][0]+=1
        if not r['文件']:continue
        b=(lib/r['文件']).read_bytes()
        assert sha(b)==r['SHA256']
        stats[k][1]+=1
        y=norm(b.decode('utf-8-sig'))
        if not any(y[i:i+8]in hits for i in range(0,len(y)-7,8)):continue
        a,z,m=longest(s,y)
        if m<15:continue
        result.append([CHILD,k,r['原序'],r['篇名'],a,z,m,bisect.bisect_right(bounds,a)+1,bisect.bisect_right(bounds,a+m-1)+1,sha(s[a:a+m].encode()),sha(b)])
        stats[k][2]+=1;stats[k][3]=max(stats[k][3],m)
    return result,stats
def url(t,i,j):return f'https://github.com/lzjluzijie/beichao/blob/{REV}/content/beichao/{t}.md#L{i}-L{j}'
def extract(b):
 h=re.sub(r'(?is)<blockquote\b.*?</blockquote>|<i class="pstatus".*?</i>','',b.decode())
 return [x.strip()for x in html.unescape(re.sub(r'<[^>]*>','',h)).splitlines()if x.strip()]
def packed(x):return ('\n\n'.join(x)+'\n').encode()
def archive(thread,id=5448):
 with gzip.open(thread)as fd:
  h=str(id).encode()
  return next(d for y in fd if h in y for d in [json.loads(y)]if d['tid']==id)
def md(p,TID=5448):
 return ['']+subprocess.check_output(['git','-C',p,'show',REV+f':content/beichao/{TID}.md']).decode().splitlines()
K='S0957'
TITLE=BOOK='立春号呼叫博铺（回帖拟题）'
AUTHOR='无头骑士'
TID=543288
TARGET=url(TID,6234,6252)
H='37bc479ebbb20b26255b1e0f1ec2a841b8061a6fa76991ade5daf4acbd95af75'
RH='63d81ad433e765d4711cb07333ccf15768b0898c4c6af9f5d6eafcda01aa1935'
def moments(b):
 for i,(seg,note)in enumerate(zip(b.decode().splitlines()[::2],['第一次呼叫，立春号报船名','首次白噪音反应，拟声与括注保留','第二次呼叫，疑有台风','再次白噪音反应，非误重','以为无人听见，含粗口','末句点破呼叫已被听见，笑话收束'])):
  yield [K,6767517,6242+2*i,5504+2*i,1+2*i,len(seg),sha(seg.encode()),note,url(TID,6242+2*i,6242+2*i)]
def frames(g,n,b):
 a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
 assert g['tid']==TID and g['post_count']==661 and len(g['posts'])==len(a)==662
 assert g['author']==7259 and all(p['post_time']in n[i] for p,i in zip(g['posts'],a))
 assert sum(p['uid']==7259 for p in g['posts'])==208
 for j,msg in {441:'回帖引用缘起',447:'他人前帖，讨论通信',448:'对话笑话，六句完整',449:'他人后帖，另议导航',451:'作者回帖，答别帖',452:'回引前两句，另提搜救设想',453:'作者对搜救设想的调侃，不接续原对话',457:'他人再引前两句，另议通信'}.items():
  u=g['posts'][j-1];z=a[j-1];last=a[j]-4
  if j in (448,451,453):assert n[z].startswith(AUTHOR+' 于 ')and u['uid']==7259
  if j==441:assert u['pid']==6767486
  if j==448:
   h=u['content'].encode()
   assert u['pid']==6767517 and (z,last)==(6234,6252) and b'pid=6767486' in h
   assert sha(h)==RH and packed(extract(h))==b
  if j in (452,457):
   assert all(n[z+4+2*i]=='> '+n[6242+2*i]for i in range(2))
  yield [K,TID,j,u['pid'],u['post_time'],n[z].split(' 于 ')[0],z,last,sha(u['content'].encode()),msg,url(TID,z,last)]
SJK='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def mirror(path,b):
 n=['']+subprocess.check_output(['git','-C',path,'show',SJK+':content/9025/543288.md']).decode().splitlines()
 assert n[5498].startswith(AUTHOR+' 于 2015-4-6 23:51:05')
 assert packed(n[5504:5515:2])==b
OPEN="2311 2312 2767 2328 2109 S0823 S0816 2178-45 S0868 S0919 S0784 S0785 S0805 S0894 S0951".split()
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PRIV={'S0770':'120','S0945':'329'}
OLD=['天顶星科技的曙光','天顶星科技的曙光续——火力电厂的大跃进']
def refs(b,c,v,o):
 t=norm(b.decode());cat={r['编号']:r for r in read(c/'catalog.csv')}
 def one(k,title,author,z):
  s=norm(z.decode('utf-8-sig'));a,d,m=longest(t,s)
  return [K,k,title,author,sha(z),len(s),a,d,m,sha(t[a:a+m].encode())]
 for k in OPEN+(list(PRIV)if v else[]):
  src=c/'text'/k/'manuscript.txt'if k in OPEN else v/'cloud'/PRIV[k]/k/'02 整理正文.txt'
  z=src.read_bytes();r=cat[k]
  assert sha(z)==r['存本SHA256']
  yield one(k,r['作品'],r['署名'],z)
 if v:
  ann=[r for r in read(c/'annex-029.csv')if r['编号']=='2311']
  assert len(ann)==2
  for j,r in enumerate(ann,1):
   z=(v/'cloud/029/2311/附录'/f'{j:03d}.txt').read_bytes()
   assert sha(z)==r['SHA256']
   yield one('2311@'+str(j),r['分件名'],AUTHOR,z)
 if o:
  for k in OLD:
   z=subprocess.check_output(['git','-C',o,'show',BASE+':data/wikitext/'+k+'.txt'])
   yield one('旧页'+k,k,'旧页对照',z)
def byauthor(source,b):
 import collections
 u=collections.Counter();hits=[];qh=[];original=[];cnt=0;s=norm(b.decode())
 alt=re.compile('白噪[音声]|我录下来了|我们丢在海上|这里是立春号|他骂你|博铺博铺|遭到麻烦了|喳喳喳喳')
 rows=[]
 for line in gzip.open(source):
  if not re.search(br'"uid"\s*:\s*7259\b',line):continue
  g=json.loads(line);tid=g['tid'];owner=g['author']==7259
  if owner:original.append(tid)
  for j,q in enumerate(g['posts'],1):
   if q['uid']!=7259:continue
   u[tid]+=1;cnt+=int(owner)
   x=norm(''.join(extract(q['content'].encode())));y=norm(re.sub('<[^>]*>','',q['content']))
   m=longest(s,x)[2];n=longest(s,y)[2];pid=q['pid']
   if m>=10 or alt.search(x):hits.append(pid)
   if n>=10 or alt.search(y):qh.append(pid)
   if owner and j==1 or pid in hits or pid in qh:
    rows.append([K,tid,'是'if owner else'否',j,pid,q['post_time'],m,n,sha(q['content'].encode()),'本篇' if pid==6767517 else '关键词对照'if pid in hits or pid in qh else'作者开篇'])
 assert (len(u),sum(u.values()),len(original),cnt)==(106,693,8,304)
 assert hits==qh==[6230433,6296212,6731657,6767517,6847853,7371467]
 return sorted(rows,key=lambda r:(r[1],r[3]))
def check(v,p,o,d,t,r,full,mirrorpath):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('radio-'+key+'-355.csv'),h)
 prior=evidence('posts','b865e49b765970f5108b5dc2c4ca9076f8d4ba3d4411ea0c58484f21e33f65fa')
 parts=evidence('lines','822d5cad1c71fabf78e3f44ef10c790fada43023d7f341da64d9f917f3f5ac7f')
 matches=evidence('project','c7b5e8d3ff636adcf8b230a1df769000d235441b3166af640f08ae10e2b435c8')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert all(prod[k]['已生成音频']=='是'for k in ('S0784','S0785'))
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-355.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']==AUTHOR and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==112
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',TITLE,'1','11','112',H,TARGET]
 s=b.decode();l=s.splitlines()[::2]
 assert len(norm(s))==74 and packed(l)==b and TITLE not in s
 assert [len(q)for q in l]==[21,13,23,13,21,21]
 assert all(q.startswith('“')and q.endswith('”')for q in l)
 assert l[1]==l[3] and len(set(l))==5 and s.count('（白噪音）')==2
 assert not re.search('[*□�]|待续|未完|唱|歌',s)
 same(list(moments(b)),parts)
 anchor,=[q for q in prior if q['发文号']=='6767517']
 assert anchor['原HTML_SHA256']==RH and anchor['署名']==AUTHOR and anchor['来源']==TARGET
 expected=[z for z in matches if z['对照编号'] in OPEN or (v and (z['对照编号']in PRIV or z['对照编号'].startswith('2311@')))or(o and z['对照编号'].startswith('旧页'))]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==21 and max(int(z['最长连续相同字数'])for z in matches)==4
 author=evidence('author','dd69e9a3dc4c8c477944f00f668a4853c99969548b3f9c715eaacee86f3d2897')
 assert len(author)==14 and sum(z['关系']=='作者开篇'for z in author)==8
 assert [z['发文号']for z in author if int(z['含引最长同文'])>=10]==['6767517']
 if t:
  n=md(t,TID);assert packed(n[6242:6253:2])==b and n[6234].startswith(AUTHOR+' 于 ')
  assert all('白噪声'in n[j]for j in [2106,2338,4266,8702])
  assert '白噪音'in md(t,546749)[3304]
  if r:
   g=archive(r,TID);same(list(frames(g,n,b)),prior)
   if full:same(byauthor(r,b),author)
 if mirrorpath:mirror(mirrorpath,b)
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/355'/K
  h=(folder/'6767517.html').read_bytes()
  assert sha(h)==RH and packed(extract(h))==b==(folder/'00 存本.txt').read_bytes()
  assert b'pid=6767486' in h and b'<img ' not in h
  rec=v/'records/audio'
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   records=(rec/f).read_text()
   assert not any(z in records for z in ['立春号呼叫博铺','博铺，博铺，这里是立春号','遭到麻烦了，好像有台风','6767517']),f
  if full:
   hits,stats=project(b,v,K)
   assert not hits and sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'六句112字核合，对照',len(expected),'组','私存原件已核'if v else'','北朝发文已核'if r else'','镜像已核'if mirrorpath else'','总集3523件已核'if full else'')
if __name__=='__main__':
 import argparse
 if not __debug__:raise SystemExit('须启用断言')
 p=argparse.ArgumentParser(description='私存库 补遗库 [原书库 [暂存分书目录]]，纯公库用 - .')
 for q in ['private','public']:p.add_argument(q,type=Path)
 for q in ['original','stage']:p.add_argument(q,nargs='?',type=Path)
 p.add_argument('--mirror',type=Path);p.add_argument('--north',type=Path);p.add_argument('--thread',type=Path)
 p.add_argument('--all',action='store_true');a=p.parse_args()
 def path(d):return None if str(d)=='-' else d
 assert not a.all or path(a.private)
 assert not a.thread or a.north
 check(path(a.private),a.public,path(a.original),a.stage,a.north,a.thread,a.all,a.mirror)
