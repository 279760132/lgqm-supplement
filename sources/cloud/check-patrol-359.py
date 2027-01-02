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
K='S0958'
TITLE=BOOK='李永薰遇临检（回帖拟题）'
AUTHOR='Nevermore'
TID=579052
TARGET=url(TID,90,102)
H='19e67f61c3111d574eab560ebec50dc2af416859594078f7672d90f32d069d50'
RH='79cfa37fcfdfdcbdc1ea0178ceeea3a3325de244574330482b555ffe738c4b4f'
SJK='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def mirror(path,b):
 n=['']+subprocess.check_output(['git','-C',path,'show',SJK+':content/9025/579052.md']).decode().splitlines()
 assert n[90].startswith(AUTHOR+' 于 2015-1-20 22:55:01')and '22:57 编辑'in n[92]
 assert packed(n[94:103:2])==b.replace(b'play',b' play ').replace(b'M',b' M')
def moments(b):
 for i,(seg,note)in enumerate(zip(b.decode().splitlines()[::2],['送礼借贷','还款压力，原第52字“的”疑衍，保留','相见，交代旧识','警察临检，引号成对，话语中断照原字','见女友，末句反转，第21字“的”照存'])):
  yield [K,6555211,94+2*i,94+2*i,1+2*i,len(seg),sha(seg.encode()),note,url(TID,94+2*i,94+2*i)]
def frames(g,n,b):
 a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
 assert g['tid']==TID and g['post_count']==24 and len(g['posts'])==len(a)==25
 assert g['author']==11044 and all(p['post_time']in n[i] for p,i in zip(g['posts'],a))
 assert [j+1 for j,p in enumerate(g['posts'])if p['uid']==91272]==[9,12,21]
 for j,msg in {1:'主题发起人引第三百二十三节《夜间娱乐》，与选本分开',2:'读者对临检情节的设问',8:'他人前帖',9:'原署五段，保留编辑时间',10:'读者回应并另作猜测',12:'同署回复其他话题',21:'同署回复其他话题',25:'另一读者回引及一句接话，未并入'}.items():
  u=g['posts'][j-1];z=a[j-1];last=a[j]-4 if j<len(a)else len(n)-4
  if j in (9,12,21):assert n[z].startswith(AUTHOR+' 于 ')and u['uid']==91272
  if j==9:
   h=u['content'].encode()
   assert u['pid']==6555211 and (z,last)==(90,102)
   assert sha(h)==RH and packed(extract(h))==b and '22:57 编辑'in h.decode()
  if j==25:assert (z,last)==(262,268)and n[94][:25]in n[264]
  yield [K,TID,j,u['pid'],u['post_time'],n[z].split(' 于 ')[0],z,last,sha(u['content'].encode()),msg,url(TID,z,last)]
OPEN="N0078 N0032 S0784 S0785 S0796 S0805 S0894 S0951 S0955".split()
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PRIV={'S0133':'021','2318':'107','2337':'094','2508':'167'}
OLD=['女归化民的新生','小姨子妓院抓姐夫','李永薰同人有没有想看的']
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
  directory=v/'cloud/167/2508'
  chapters=sorted((directory/'分章').glob('*.txt'))
  assert len(chapters)==24
  for j,q in enumerate(chapters,1):
   z=q.read_bytes()
   assert norm(z.decode()) in norm((directory/'02 整理正文.txt').read_text())
   yield one('2508@'+str(j).zfill(2),cat['2508']['作品']+'第'+str(j)+'件',cat['2508']['署名'],z)
 if o:
  for k in OLD:
   z=subprocess.check_output(['git','-C',o,'show',BASE+':data/wikitext/'+k+'.txt'])
   yield one('旧页'+k,k,'旧页对照',z)
def byauthor(source,b):
 import collections
 u=collections.Counter();rows=[];s=norm(b.decode())
 terms=re.compile('李永薰|李永熏|黄天宇|黄元老|生日礼物|月光族|临检|银行借|警察局查房|小姨子|永薰|永熏')
 for line in gzip.open(source):
  if not re.search(br'"uid"\s*:\s*91272\b',line):continue
  g=json.loads(line);tid=g['tid'];owner=g['author']==91272
  for j,q in enumerate(g['posts'],1):
   if q['uid']!=91272:continue
   u[tid]+=1
   x=norm(''.join(extract(q['content'].encode())));y=norm(re.sub('<[^>]*>','',q['content']))
   m=longest(s,x)[2];n=longest(s,y)[2];pid=q['pid']
   if tid==586616 or m>=10 or n>=10 or terms.search(x)or terms.search(y):
    why={6555211:'本篇',6776823:'已制N0078原发',7104256:'仅同称呼，另帖提问'}.get(pid,'引文或关键词对照')
    rows.append([K,tid,'是'if owner else'否',j,pid,q['post_time'],m,n,sha(q['content'].encode()),why])
 assert (len(u),sum(u.values()))==(28,31)
 return sorted(rows,key=lambda r:(r[1],r[3]))
def check(v,p,o,d,t,r,full,mirrorpath):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('patrol-'+key+'-359.csv'),h)
 prior=evidence('posts','f74770503cbfa4178c03ff2724bb2046087be1f4dc280beb2f84c84215ad4f28')
 parts=evidence('lines','d9f21e28f547d06e52b5fc9f028cb0d6bb39d0415c5151964ad8dbb921ec0ca0')
 matches=evidence('project','f116313976bbf375dd1d93e04d0c59c3514cdbb1807635a48ec8bb2042c67cc1')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert all(prod[k]['已生成音频']=='是'for k in ('N0078','N0032'))
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-359.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']==AUTHOR and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==420
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',TITLE,'1','9','420',H,TARGET]
 s=b.decode();l=s.splitlines()[::2]
 assert len(norm(s))==387 and packed(l)==b and TITLE not in s
 assert [len(q)for q in l]==[105,96,105,86,28] and len(set(l))==5
 assert s.count('“')==s.count('”')==1 and '“'in l[3] and l[3].endswith('。。。”')
 assert l[1][49:53]=='走上的了'and l[4][20]=='的' and l[4].endswith('。。。')
 assert not re.search('[*□�]|待续|未完|唱|歌|林铭|林百户',s)
 same(list(moments(b)),parts)
 anchor,=[q for q in prior if q['发文号']=='6555211']
 assert anchor['原HTML_SHA256']==RH and anchor['署名']==AUTHOR and anchor['来源']==TARGET
 expected=[z for z in matches if z['对照编号'] in OPEN or (v and (z['对照编号']in PRIV or z['对照编号'].startswith('2508@')))or(o and z['对照编号'].startswith('旧页'))]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==40 and max(int(z['最长连续相同字数'])for z in matches)==6
 author=evidence('author','85cf18a07653cec5702925c62dae10a09983ca7c0c69e80f4d51b872f1944e1f')
 assert len(author)==3 and [z['发文号']for z in author if int(z['含引最长同文'])>=10]==['6555211']
 if t:
  n=md(t,TID);assert packed(n[94:103:2])==b and n[90].startswith(AUTHOR+' 于 ')
  assert '22:57 编辑'in n[92] and '夜间娱乐'in n[12] and longest(norm(s),norm(n[264]))[2]==47
  assert packed(md(t,586616)[144:157:2])==(c/'text/N0078/manuscript.txt').read_bytes()
  assert '小姨子'in md(t,597646)[30] and '不写了'in md(t,579480)[150]
  lead=md(t,613300)[440];assert '小姨子笑问林百户'in lead and '3500321442'in lead
  if r:
   g=archive(r,TID);same(list(frames(g,n,b)),prior)
   if full:same(byauthor(r,b),author)
 if mirrorpath:mirror(mirrorpath,b)
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/359'/K
  h=(folder/'6555211.html').read_bytes()
  assert sha(h)==RH and packed(extract(h))==b==(folder/'00 存本.txt').read_bytes()
  assert b'<blockquote' not in h and b'<img ' not in h and b'pstatus' in h
  rec=v/'records/audio'
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   records=(rec/f).read_text()
   assert not any(z in records for z in ['李永薰遇临检','李永熏遇临检','李永薰来到临高后','生日当天李永薰','6555211']),f
  if full:
   hits,stats=project(b,v,K)
   assert not hits and sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'五段420字核合，对照',len(expected),'组','私存原件已核'if v else'','北朝发文已核'if r else'','镜像已核'if mirrorpath else'','总集3523件已核'if full else'')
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
