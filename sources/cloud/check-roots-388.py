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
K='S0964'
TITLE=BOOK='关于澳宋风水无处寻和澳宋文化的解释'
AUTHOR='巧虎'
TID=672347
TARGET=url(TID,4,18)
SJK='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
H='8ef46a83b4cb23e723f316119ddfabc340ef1e5bb4564d6e4fa35073f644c376'
RH='77ae96bba3f739f18bd91039ff5aa006f8cad1db065d01141f7eda7d09397363'
def mirror(path,b):
 n=['']+subprocess.check_output(['git','-C',path,'show',SJK+':content/9025/672347.md']).decode().splitlines()
 assert n[4]=='title: "'+TITLE+'"'and n[5]=='author: '+AUTHOR
 assert n[10].startswith(AUTHOR+' 于 2016-11-1 00:06:33')and '00:10 编辑'in n[12]
 assert packed(n[14:19:2])==b
def moments(b):
 for i,(s,note)in enumerate(zip(b.decode().splitlines()[::2],['祭祀困境、诸圣与道君合议更制，含制度说明','明廷寻祖坟未果，扣回原题','末句交代明朝一方拟托口吻，仍在选本内'])):
  yield [K,9177778,14+i*2,14+i*2,1+2*i,len(s),sha(s.encode()),note,url(TID,14+i*2,14+i*2)]
def frames(thread,north,b):
 n=md(north,TID);g=archive(thread,TID)
 assert g['title']==TITLE and g['post_count']==0 and len(g['posts'])==1 and g['author']==67178
 assert n[4]=="title: '"+TITLE+"'"and n[5]=='author: '+AUTHOR
 u=g['posts'][0];h=u['content'].encode()
 assert u['pid']==9177778 and u['uid']==g['author'] and u['post_time']in n[10] and n[10].startswith(AUTHOR+' 于 ')
 assert n[12].strip() in u['content']and '00:10 编辑'in n[12] and sha(h)==RH and packed(extract(h))==b
 assert packed(n[14:19:2])==b and n[20]=='---------' and not any(n[21:])
 yield [K,TID,1,u['pid'],u['post_time'],AUTHOR,10,18,sha(h),'第4行原题，第12行编辑记录，14、16、18行全收',TARGET]
OPEN='S0745 2932 2910 2920 S0658 S0833'.split()
PRIV={}
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
OLD=['澳洲棋','前澳宋史','元老院本纪','澳宋史知识点','髡事指录','澳宋史——本纪第一(文德嗣)']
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
def byauthor(source,b):
 import collections
 u=collections.Counter();rows=[];s=norm(b.decode());anchors=set()
 for line in gzip.open(source):
  if not any(t in line for t in [b'67178',b'9177778','澳宋风水无处寻'.encode(),'遍寻宋人祖坟'.encode()]):continue
  g=json.loads(line);tid=g['tid'];owner=g['author']==67178
  for j,q in enumerate(g['posts'],1):
   if any(t in q['content']for t in ['pid=9177778&','澳宋风水无处寻','遍寻宋人祖坟']):anchors.add((tid,j,q['pid']))
   if q['uid']!=67178:continue
   u[tid]+=1
   x=norm(''.join(extract(q['content'].encode())))
   y=norm(re.sub('<[^>]*>','',q['content']))
   m=longest(s,x)[2];n=longest(s,y)[2];pid=q['pid']
   if max(m,n)>=7 or (owner and j==1) or re.search('祖坟|宗族|祭祀|丧葬|风水',x):
    why='本篇'if pid==9177778 else '同署对照'
    rows.append([K,tid,'是'if owner else'否',j,pid,q['post_time'],m,n,sha(q['content'].encode()),why])
 assert anchors=={(672347,1,9177778)} and len(u)==108 and sum(u.values())==282
 return sorted(rows,key=lambda r:(r[1],r[3]))
def check(v,p,o,d,t,r,full,mirrorpath):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('roots-'+key+'-388.csv'),h)
 prior=evidence('posts','590ef8d38662089cc3f00e8d55dbee47730f9eaa7daf83a3ac77555e3850072b')
 parts=evidence('lines','13ce1f7a0031e15d3f28a828025490713dc83734d2945ae1f3809bcdefd9eba3')
 matches=evidence('project','76f2b7785bc5dccd606785ab302df340086b66e39c1392a0bdc3e8c22fa596f0')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert all(prod[k]['已生成音频']=='是'for k in ('2910','2920'))
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-388.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']==AUTHOR and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==278
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',TITLE,'1','5','278',H,TARGET]
 s=b.decode().strip();l=s.splitlines()[::2]
 assert len(norm(s))==246 and packed(l)==b and TITLE not in s and [len(z)for z in l]==[180,70,28]
 assert '诸圣和道君'in l[0]and '遍寻宋人祖坟而不可得'in l[1] and '流通券'in l[2]
 assert len(set(l))==3 and s.count('（')==s.count('）')==1 and not re.search('[*□�]|待续|未完|唱',s)
 same(list(moments(b)),parts)
 anchor,=prior
 assert anchor['发文号']=='9177778' and anchor['原HTML_SHA256']==RH and anchor['署名']==AUTHOR and anchor['来源']==TARGET
 expected=[z for z in matches if z['对照编号']in OPEN or(o and z['对照编号'].startswith('旧页'))]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==12 and max(int(z['最长连续相同字数'])for z in matches)==4
 author=evidence('author','87ff6f03f662eccda67ecb14a15735e6189acee55e95454141b625d383f37be7')
 assert len(author)==46 and [z['发文号']for z in author if max(int(z[a])for a in ['去引最长同文','含引最长同文'])>14]==['9177778']
 if t:
  n=md(t,TID);assert n[10].startswith(AUTHOR+' 于 ')and n[4]=="title: '"+TITLE+"'"and '00:10 编辑'in n[12]
  assert packed(n[14:19:2])==b
  if r:
   same(list(frames(r,t,b)),prior)
   if full:same(byauthor(r,b),author)
 if mirrorpath:mirror(mirrorpath,b)
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/388'/K
  h=(folder/'9177778.html.txt').read_bytes()
  assert sha(h)==RH and packed(extract(h))==b==(folder/'00 存本.txt').read_bytes()
  assert b'<img 'not in h and b'<blockquote' not in h and '00:10 编辑'in h.decode()
  rec=v/'records/audio'
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   records=(rec/f).read_text()
   assert not any(z in records for z in ['澳宋风水无处寻','9177778','遍寻宋人祖坟','废澳宋宗族']),f
  if full:
   hits,stats=project(b,v,K)
   assert not hits and sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'三段278字核合，对照',len(expected),'组','原发已核'if v else'','北朝发文已核'if r else'','镜像已核'if mirrorpath else'','总集3523件已核'if full else'')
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
