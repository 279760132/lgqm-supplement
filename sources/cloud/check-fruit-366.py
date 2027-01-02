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
K='S0959'
TITLE=BOOK='火龙果的来历（回帖拟题）'
AUTHOR='乌索普'
TID=676892
TARGET=url(TID,112,134)
SJK='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
H='d184c853627d82d4dc64b24cf9a868b42afa3224692741c6758f06a861b31219'
RH='655662488a9d5f0b48f98724308a6e8888025105a296abe3001f04e336ffa325'
def mirror(path,b):
 n=['']+subprocess.check_output(['git','-C',path,'show',SJK+':content/9025/676892.md']).decode().splitlines()
 assert n[112].startswith(AUTHOR+' 于 2016-12-7 11:34:33')and 'Brain1127'in n[114]
 assert packed(n[120:133:2])==b.replace(b'D',b'D ',1).replace(b'D+n',b'D+n ')
def moments(b):
 for i,(seg,note)in enumerate(zip(b.decode().splitlines()[::2],['误带，镜像在D后多一空格','发现，D+n保留不定数，镜像在n后多一空格','命名，第26字起“红龙果”原样，勿据旧稿互换品种','特供及远销，第11字起“规划民”原样','私下说法，第44字“仍”疑同音误写，未改','公开说法','两人反应，篇末'])):
  yield [K,9317404,122+2*i,120+2*i,1+2*i,len(seg),sha(seg.encode()),note,url(TID,122+2*i,122+2*i)]
def frames(thread,north,b):
 wanted={676892:{1:'题主问水果量产',6:'读者首次提火龙果',10:'被引原楼，忆及误带传闻，未指明篇名',13:'Scat谈果品，非本篇',15:'前帖另问绿橙',16:'乌索普引第10帖后另写七段，取自写部分'},
 601568:{45:'Scat经济篇原第8节异写，末三段见旧页138至142',47:'口味评论',50:'回引与口味评论',52:'读者评论',53:'答第52条'},
 614921:{44:'Scat肇庆之战写院墙，非果品来历'},551341:{23:'Scat谈琉球引种设想'},777622:{5:'产业清单第0159项',10:'读者提及旧梗'}}
 gs={}
 for line in gzip.open(thread):
  if not any(str(t).encode()in line for t in wanted):continue
  g=json.loads(line);t=g['tid']
  if t in wanted:gs[t]=g
 assert set(gs)==set(wanted)
 for t,items in wanted.items():
  n=md(north,t);g=gs[t];a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
  assert len(g['posts'])==len(a)
  if t==TID:
   assert g['post_count']==15 and len(a)==16 and g['author']==103618
   assert all(p['post_time']in n[i]for p,i in zip(g['posts'],a))
   assert [q['pid']for q in g['posts']if q['uid']==102011]==[9317404]
  for j,msg in items.items():
   u=g['posts'][j-1];z=a[j-1];last=a[j]-4 if j<len(a)else len(n)-4
   assert u['post_time']in n[z] and (j==16 and t==TID or u['uid']!=102011)
   if t==TID and j==16:
    h=u['content'].encode();assert u['pid']==9317404 and (z,last)==(112,134)
    assert sha(h)==RH and b'pid=9297855' in h and packed(extract(h))==b
   if (t,j)in [(TID,13),(601568,45),(614921,44),(551341,23)]:assert u['uid']==83987
   yield [K,t,j,u['pid'],u['post_time'],n[z].split(' 于 ')[0],z,last,sha(u['content'].encode()),msg,url(t,z,last)]
OPEN="2186 2262 2737 2387 2577 2706".split()
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PRIV={'2739':'257','N0079':'049'}
OLD=['第二次澳明战争系列-经济篇','肇庆之战','关于从伪明女特务手中救援吴南海元老的报告','吴南海的袜子','澳宋小误会——我选吴南海','聆听吴南海讲故事']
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
 if o:
  for k in OLD:
   z=subprocess.check_output(['git','-C',o,'show',BASE+':data/wikitext/'+k+'.txt'])
   yield one('旧页'+k,k,'旧页对照',z)
   if k==OLD[0]:
    x=['']+z.decode().splitlines()
    assert (x[124],x[144])==('==8==','==9==')
    yield one('旧页2706第八节插叙',k+'第138至142行','Scat',packed(x[138:143:2]))
def byauthor(source,b):
 import collections
 u=collections.Counter();rows=[];s=norm(b.decode());fruits=set()
 for line in gzip.open(source):
  if not (b'102011'in line or '火龙果'.encode()in line or '红龙果'.encode()in line):continue
  g=json.loads(line);tid=g['tid'];owner=g['author']==102011
  for j,q in enumerate(g['posts'],1):
   x=norm(''.join(extract(q['content'].encode())))
   if '火龙果'in x or '红龙果'in x:fruits.add(q['pid'])
   if q['uid']!=102011:continue
   u[tid]+=1
   y=norm(re.sub('<[^>]*>','',q['content']))
   m=longest(s,x)[2];n=longest(s,y)[2];pid=q['pid']
   why='本篇'if pid==9317404 else '同署别帖'
   rows.append([K,tid,'是'if owner else'否',j,pid,q['post_time'],m,n,sha(q['content'].encode()),why])
 assert fruits=={12454570,12454707,9297416,9297855,9317404,7609705,7282475,7282703,7286694,7287393,7287697,5756629}
 assert (len(u),sum(u.values()))==(33,38)
 return sorted(rows,key=lambda r:(r[1],r[3]))
def check(v,p,o,d,t,r,full,mirrorpath):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('fruit-'+key+'-366.csv'),h)
 prior=evidence('posts','baae5bf70402c4a61d37ee3e50853ce56ca0e2878b562208e9361b65a42eee3c')
 parts=evidence('lines','3c5daeed21f5bc382168cd681d83537ef2979ad617b26869c39c20a341eb511d')
 matches=evidence('project','b5652aac12bca133b38657a5ce24c2158044d667ded595fe53e3cf64ad109ddd')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert all(prod[k]['已生成音频']=='是'for k in ('2186','2262','2737','2387'))
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-366.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']==AUTHOR and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==225
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',TITLE,'1','13','225',H,TARGET]
 s=b.decode();l=s.splitlines()[::2]
 assert len(norm(s))==204 and packed(l)==b and TITLE not in s
 assert [len(q)for q in l]==[19,39,40,31,55,23,18] and len(set(l))==7
 assert not re.search('[*□�]|待续|未完|唱|歌|“|”|Brain1127',s)
 assert l[1].startswith('D+n日')and l[2][25:28]=='红龙果'and l[3][10:13]=='规划民'and l[4][43]=='仍'
 assert '张允幂一号红心' in l[2]and '林子琪二号白心'in l[2]and l[-1].endswith('再也不吃火龙果。')
 same(list(moments(b)),parts)
 anchor,=[q for q in prior if q['发文号']=='9317404']
 assert anchor['原HTML_SHA256']==RH and anchor['署名']==AUTHOR and anchor['来源']==TARGET
 expected=[z for z in matches if z['对照编号'] in OPEN or (v and z['对照编号']in PRIV)or(o and z['对照编号'].startswith('旧页'))]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==15 and max(int(z['最长连续相同字数'])for z in matches)==5
 author=evidence('author','31ef85e9cc3abe3e3f99ab4c1dd2668fcf3163facd8a4c4dc6ce4de4c68af259')
 assert len(author)==38 and [z['发文号']for z in author if max(int(z[a])for a in ['去引最长同文','含引最长同文'])>5]==['9317404']
 chapters=[q for q in read(c/'chapters-027.csv')if q['编号']=='2706']
 assert [q['顺序']for q in chapters]==['1','2']
 assert [q['来源'].split('#')[-1]for q in chapters]==['L34','L40']
 pieces=[(c/'text/2706/chapters'/('%03d.txt'%i)).read_bytes()for i in (1,2)]
 assert b''.join(pieces)==(c/'text/2706/manuscript.txt').read_bytes()and all('火龙果'not in x.decode()for x in pieces)
 if t:
  n=md(t,TID);assert packed(n[122:135:2])==b and n[112].startswith(AUTHOR+' 于 ')
  assert 'Brain1127'in n[68] and n[116][2:]==n[70] and n[118][2:6]==n[72][:4]
  y=md(t,601568);assert (y[554],y[634])==('8','9')
  assert '红子琪一号'in y[572]and '白允幂一号'in y[572]
  assert sha(packed(y[568:573:2]))==next(row['对照SHA256'] for row in matches if row['对照编号']=='旧页2706第八节插叙')
  if r:
   same(list(frames(r,t,b)),prior)
   if full:same(byauthor(r,b),author)
 if mirrorpath:mirror(mirrorpath,b)
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/366'/K
  h=(folder/'9317404.html').read_bytes()
  assert sha(h)==RH and packed(extract(h))==b==(folder/'00 存本.txt').read_bytes()
  assert h.count(b'<blockquote')==1 and b'pid=9297855' in h and b'<img 'not in h
  rec=v/'records/audio'
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   records=(rec/f).read_text()
   assert not any(z in records for z in ['火龙果','红龙果','乌索普','9317404']),f
  if full:
   hits,stats=project(b,v,K)
   assert not hits and sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'七段225字核合，对照',len(expected),'组','私存原件已核'if v else'','北朝发文已核'if r else'','镜像已核'if mirrorpath else'','总集3523件已核'if full else'')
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
