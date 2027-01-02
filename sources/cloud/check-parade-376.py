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
K='S0961'
TITLE=BOOK='阅兵台上的进军令（回帖拟题）'
AUTHOR='平成球圣'
TID=39277
TARGET=url(TID,5784,5790)
SJK='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
H='03d9ff2c6cdfdf1b17ff005af21e6380eed79afabbbb03359660ef8ef7f93013'
RH='ebe1e0239867b8b334a9e3567ba0056cf99b6b96639701e27ee0b3c0c81a8627'
FULL='91a4c9abe1a8ebca671b5bb1af4bb48af30a95fa24a4e4fca186c453352dc670'
NOTE='519bba43bd6782b7fb131c4258ddef6038db50f2fc5ff47716b47e61524ed642'
def mirror(path,b):
 n=['']+subprocess.check_output(['git','-C',path,'show',SJK+':content/9025/039277.md']).decode().splitlines()
 assert n[5062].startswith(AUTHOR+' 于 2012-6-8 23:00:05')and '23:12 编辑'in n[5064]and sha(packed([n[5066]]))==NOTE
 assert packed([n[5068]])==b
def moments(b):
 s=b.decode().strip()
 yield [K,903222,5788,5066,'附录001',46,NOTE,'作者对先前议题的回复，说明创作设想，散列含末换行',url(TID,5788,5788)]
 yield [K,903222,5790,5068,1,len(s),sha(b),'全文一段，第1至299字为叙事与引语提示，第300字起戏拟碑文，436字起至497字为进军令。散列含末换行',url(TID,5790,5790)]
def frames(thread,north,b):
 n=md(north,TID);g=archive(thread,TID)
 a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
 assert g['post_count']==591 and len(a)==len(g['posts'])==592 and g['author']==7123
 assert all(p['post_time']in n[i]for p,i in zip(g['posts'],a))
 for j,msg in {1:'题主钱水廷',173:'题主邀改写平氏还乡团',208:'同署平家还乡团改稿，见2247',384:'前条谈交易及声誉',385:'5786编辑，5788附言，5790完整场景',386:'另答前人议题',389:'同署转谈流民',391:'同署答复收流民',577:'同署南国山河，另作'}.items():
  u=g['posts'][j-1];z=a[j-1];last=a[j]-4
  if j in (208,385,389,391,577):assert u['uid']==9715 and n[z].startswith(AUTHOR+' 于 ')
  if j==385:
   h=u['content'].encode()
   assert u['pid']==903222 and (z,last)==(5784,5790)and sha(h)==RH and b'<blockquote' not in h and extract(h)==[n[5788],n[5790]]
  yield [K,TID,j,u['pid'],u['post_time'],n[z].split(' 于 ')[0],z,last,sha(u['content'].encode()),msg,url(TID,z,last)]
OPEN="2446 2448 S0244 N0051 S0774 2230 2247 2245 2246 2088 2447 2419 2450 2178-90".split()
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PRIV={'2360':'','F25':'045','2225':'094','2365':'100','2815':'028'}
OLD=['平氏还乡团·追加前传东南亚参谋贸易篇','南国山河','发动机计划-日本副本-长崎海战','广东粮食收购','郁金香行动','北进','向北']
def refs(b,c,v,o):
 t=norm(b.decode());cat={r['编号']:r for r in read(c/'catalog.csv')}
 def one(k,title,author,z):
  s=norm(z.decode('utf-8-sig'));a,d,m=longest(t,s)
  return [K,k,title,author,sha(z),len(s),a,d,m,sha(t[a:a+m].encode())]
 for k in OPEN+(list(PRIV)if v else[]):
  src=c/'text'/k/'manuscript.txt'if k in OPEN else v/'cloud'/PRIV[k]/k/'02 整理正文.txt'
  if k=='2360':src=v/'library/临高启明同人底稿续校/未完或缺文/2360 平氏还乡团·追加前传东南亚参谋贸易篇/02 正文.txt'
  z=src.read_bytes();r=cat[k]
  assert sha(z)==r['存本SHA256']
  yield one(k,r['作品'],r['署名'],z)
 if o:
  for k in OLD:
   z=subprocess.check_output(['git','-C',o,'show',BASE+':data/wikitext/'+k+'.txt'])
   yield one('旧页'+k,k,'旧页对照',z)
def byauthor(source,b):
 import collections
 u=collections.Counter();rows=[];s=norm(b.decode());anchors=set()
 for line in gzip.open(source):
  if not any(t in line for t in [b'9715',b'903222','北仞城北门新扩建'.encode(),'华夏兴亡，在此一役'.encode()]):continue
  g=json.loads(line);tid=g['tid'];owner=g['author']==9715
  for j,q in enumerate(g['posts'],1):
   if any(t in q['content']for t in ['pid=903222&','北仞城北门新扩建','华夏兴亡，在此一役']):anchors.add((tid,j,q['pid']))
   if q['uid']!=9715:continue
   u[tid]+=1
   x=norm(''.join(extract(q['content'].encode())))
   y=norm(re.sub('<[^>]*>','',q['content']))
   m=longest(s,x)[2];n=longest(s,y)[2];pid=q['pid']
   if max(m,n)>=5 or pid in [662311,876151,903222,936052] or re.search('阅兵台|进军令|北仞城|阅兵式|方阵|纪念碑',x):
    why='本篇'if pid==903222 else '同署对照'
    rows.append([K,tid,'是'if owner else'否',j,pid,q['post_time'],m,n,sha(q['content'].encode()),why])
 assert anchors=={(39277,385,903222)} and len(u)==57 and sum(u.values())==319
 return sorted(rows,key=lambda r:(r[1],r[3]))
def check(v,p,o,d,t,r,full,mirrorpath):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('parade-'+key+'-376.csv'),h)
 prior=evidence('posts','1bb988183396e84f379eae96b02727737dee7141db292c6ad3f5e5e90c151731')
 parts=evidence('lines','510af59ce13aceda7eeaf0948f8e64ae8e62d8b81ce758f7f4286f6424b4ffcc')
 matches=evidence('project','0ce0c6a1084492f7875182b20affcc967621c193f2ec5b2ac2fc7aefeec21715')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert all(prod[k]['已生成音频']=='是'for k in ('2446','2448','S0244','N0051','S0774'))
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-376.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']==AUTHOR and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==497
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',TITLE,'1','1','497',H,TARGET]
 s=b.decode().strip()
 assert len(norm(s))==430 and packed([s])==b and TITLE not in s
 assert len(s)==497 and s.count('“')==s.count('”')==7 and s[1:4]=='北仞城'
 assert s[288:291]=='文主席' and s[299:].startswith('“三年') and s[435:].startswith('“同志') and s.endswith('向全国进军的命令”')
 assert not re.search('[*□�]|待续|未完|唱|后金',s)
 same(list(moments(b)),parts)
 ann=find(d/'附录.csv' if d else c/'annex-376.csv')
 assert ann['顺序']=='1' and ann['SHA256']==NOTE and ann['非空白字符']=='46' and ann['来源']==url(TID,5788,5788)
 anchor,=[q for q in prior if q['发文号']=='903222']
 assert anchor['原HTML_SHA256']==RH and anchor['署名']==AUTHOR and anchor['来源']==TARGET
 expected=[z for z in matches if z['对照编号']in OPEN or(v and z['对照编号']in PRIV)or(o and z['对照编号'].startswith('旧页'))]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==26 and max(int(z['最长连续相同字数'])for z in matches)==4
 author=evidence('author','010d7c2e26c102d9c6f635fc4d32d19f13fdc76a0b62e48952ffab70e9815d63')
 assert len(author)==4 and [z['发文号']for z in author if max(int(z[a])for a in ['去引最长同文','含引最长同文'])>4]==['903222']
 if t:
  n=md(t,TID);assert packed([n[5790]])==b and n[5784].startswith(AUTHOR+' 于 ')
  assert '23:12 编辑'in n[5786] and '大反攻'in n[5788]and sha(packed(n[5788:5791:2]))==FULL
  assert '平氏还乡团改一下'in n[2548] and '改了一下'in n[3022] and '南国山河'in n[8392]
  if r:
   same(list(frames(r,t,b)),prior)
   if full:same(byauthor(r,b),author)
 if mirrorpath:mirror(mirrorpath,b)
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/376'/K
  h=(folder/'903222.html.txt').read_bytes();note=(folder/'附录/001.txt').read_bytes()
  assert sha(h)==RH and sha(note)==NOTE and sha(note+b'\n'+b)==FULL
  assert packed(extract(h))==note+b'\n'+b==(folder/'原楼两段.txt').read_bytes()
  assert b==(folder/'00 存本.txt').read_bytes() and b'<blockquote'not in h and b'<img 'not in h
  rec=v/'records/audio'
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   records=(rec/f).read_text()
   assert not any(z in records for z in ['阅兵台上的进军令','903222','北仞城北门新扩建','华夏兴亡，在此一役']),f
  if full:
   hits,stats=project(b,v,K)
   assert not hits and sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'一段497字及附言46字，对照',len(expected),'组','私存原件已核'if v else'','北朝发文已核'if r else'','镜像已核'if mirrorpath else'','总集3523件已核'if full else'')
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
