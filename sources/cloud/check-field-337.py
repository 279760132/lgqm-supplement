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
K='S0947'
BOOK='朱皇帝问计肥田，王翰林奉旨炖屎'
AUTHOR='scloolk'
TARGET=url(5448,6304,6318)
H='c6f3814193ebae885ccb029c3011a0c3caebbb19087ad62d1381e65b504d38a4'
RH='ba0df3ddaa31bd912a56b0b0f770f374dbdc1399f1dae2432de52fa4d8902686'
OLD='6d9ead7d1d4a905d9a43a33e90d00e7b5c0eb315169aac0a60204921a2fbdb76'
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
OLDFP='8ca269d1e0f21209c6929043a7457ace6be65c871bbf09aa2852be89371cd359'
OPEN='2878 2921 2127 2879 S0054 2084 S0827 S0829'.split()
OLDPARTS={82:(674,'澳乐',82),106:(884,'澳乐',105),107:(890,'马骐骥',106),108:(899,'狸奴',107),129:(1031,'髡人业农',128)}
def refs(b,c,v,o):
 t=norm(b.decode());cat={r['编号']:r for r in read(c/'catalog.csv')}
 def one(k,title,author,z):
  s=norm(z.decode('utf-8-sig'));a,d,m=longest(t,s)
  return [K,k,title,author,sha(z),len(s),a,d,m,sha(t[a:a+m].encode())]
 for k in OPEN:
  z=(c/'text'/k/'manuscript.txt').read_bytes();r=cat[k]
  assert sha(z)==r['存本SHA256']
  yield one(k,r['作品'],r['署名'],z)
 if v:
  lib=v/'library/临高启明同人底稿总集'
  docs=[r for r in read(lib/'底稿索引.csv')if r['卷号']=='2014']
  assert len(docs)==155
  for j,r in enumerate(docs,1):
   z=(lib/r['文件']).read_bytes()
   assert sha(z)==r['SHA256']
   yield one(f"2014@{j}",r['篇名'],r['作者'],z)
 if o:
  z=subprocess.check_output(['git','-C',o,'show',BASE+':data/wikitext/髡事指录.txt'])
  assert sha(z)==OLDFP
  lines=['']+z.decode().splitlines()
  for line,name,part in OLDPARTS.values():assert lines[line].strip('=').strip()==name
  assert all(term not in z.decode() for term in [BOOK,AUTHOR,'王翰林','炖屎','物化而肥田'])
  yield one('旧页2014','髡事指录','多人',z)
def receipts(v):
 root=v/'records/audio';lib=v/'library/临高启明同人底稿总集'
 by=lambda rows:[r for r in rows if r['卷号']=='2014']
 p=by(read(root/'逐集视频.csv'));d=by(read(root/'底稿对照.csv'));t=by(read(lib/'底稿索引.csv'))
 assert len(p)==139 and len(d)==153 and len(t)==155
 for num,(line,name,part)in OLDPARTS.items():
  x,=[r for r in p if r['分P']==str(part)]
  assert x['标题'].split()==[f'原目录{num}',name]
  y,=[r for r in d if r['原序']==str(num)and r['标题']==name]
  z,=[r for r in t if r['原序']==str(num)and r['篇名']==name]
  assert (y['SHA256']!=z['SHA256'])==(num==107)
  yield [K,'2014',num,name,line,part,y['SHA256'],z['SHA256'],'两处指纹不同，分别保留'if num==107 else'两处指纹同']
def para(b):
 notes=['原题保留','问访及化肥传闻','王某献议','试行','案结','文内末评，保留']
 for i,(s,note) in enumerate(zip(b.decode().strip().split('\n\n'),notes,strict=True)):
  j=6306 if i==0 else 6308+2*i
  yield [K,10983350,i+1,j,1+2*i,count(s.encode()),sha(s.encode()),note,url(5448,j,j)]
FRAME={536:'同一转贴账号，原目录106',537:'另署，非本篇',538:'原题、署名和五段正文',539:'原目录107，另题另署',540:'引马骐骥问来源',541:'答上楼，贴吧链接不外推为本篇确证',542:'原目录108，另题另署'}
def context(g,n,b):
 posts=g['posts'];a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
 assert g['tid']==5448 and g['post_count']==547 and len(posts)==len(a)==548
 assert all(p['post_time']in n[i]for p,i in zip(posts,a))
 for j,remark in FRAME.items():
  i=a[j-1];end=a[j]-4;x=posts[j-1];h=x['content'].encode()
  assert n[end+2].startswith('-----')
  if j==538:
   assert x['pid']==10983350 and sha(h)==RH and sha(packed(extract(h)))==OLD
   assert n[i].startswith('xuelindiao 于 ') and extract(h)==[n[m]for m in range(6306,6319,2)]
   assert extract(h)==[BOOK,'作者：'+AUTHOR,*b.decode().strip().split('\n\n')[1:]]
  if j in [536,538,539,541,542]:assert x['uid']==98583
  yield [K,5448,j,x['pid'],x['post_time'],n[i].split(' 于 ')[0],i,end,sha(h),remark,url(5448,i,end)]
def check(v,p,o,d,t,r,full):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('field-'+key+'-337.csv'),h)
 prior=evidence('posts','67db94563e05fe18e6aefa1677607a139746d33e27032ff49d5e3e0796ab575f')
 parts=evidence('lines','60d7f6c14cdc36f59d01cc23ee36b2af475faf87c072ab747f5547f1a4e19982')
 matches=evidence('project','fdc84cf31ddbecfef38aeb9d94757f81ce8a2e18bad4fa174cc3518784e50aa6')
 rec=evidence('receipts','7dd402b0322f618776003a5f322c797b8d6d681f45034e0ac20e93aaf9dd5ee6')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert prod['2014']['作品']=='髡事指录'
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-337.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']==AUTHOR and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==260
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',BOOK,'1','11','260',H,TARGET]
 s=norm(b.decode());u=b.decode().rstrip('\n').split('\n\n')
 assert len(u)==len(set(u))==6 and len(s)==223 and len(b.splitlines())==11 and packed(u)==b
 assert not re.search('[*□�]|待续|未完|唱|歌',b.decode())
 assert all(z.count(left)==z.count(right)for z in u for left,right in ('《》','“”','（）'))
 assert u[0]==BOOK and '上令查访'in u[1]and '遂无敢言'in u[4]and u[5].startswith('呜呼')
 raw=packed([BOOK,'作者：'+AUTHOR,*u[1:]]);assert sha(raw)==OLD
 same(list(para(b)),parts)
 assert prior[2]['原HTML_SHA256']==RH and prior[2]['来源']==TARGET and prior[2]['发文号']=='10983350'
 expected=[z for z in matches if z['对照编号']in OPEN or (v and z['对照编号'].startswith('2014@'))or(o and z['对照编号']=='旧页2014')]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==164 and max(int(z['最长连续相同字数'])for z in matches)==3
 if t:
  n=md(t);assert packed([n[j]for j in range(6306,6319,2)])==raw
  if r:same(list(context(archive(r),n,b)),prior)
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/337'/K
  h=(folder/'10983350.html').read_bytes()
  assert sha(h)==RH and packed(extract(h))==raw==(folder/'00 存本.txt').read_bytes()
  same(list(receipts(v)),rec)
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   records=(v/'records/audio'/f).read_text().casefold()
   assert not any(z in records for z in '朱皇帝问计 问计肥田 王翰林 炖屎 物化而肥田 scloolk 10983350'.split()),f
  if full:
   hits,stats=project(b,v,K)
   assert not hits and sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'原题及五段260字核合，版本对照',len(expected),'组','私存原件已核'if v else'','北朝发文已核'if r else'','总集3523件已核'if full else'')
if __name__=='__main__':
 import argparse
 if not __debug__:raise SystemExit('须启用断言')
 p=argparse.ArgumentParser(description='私存库 补遗库 [原书库 [暂存分书目录]]，纯公库用 - .')
 for q in ['private','public']:p.add_argument(q,type=Path)
 for q in ['original','stage']:p.add_argument(q,nargs='?',type=Path)
 p.add_argument('--north',type=Path);p.add_argument('--thread',type=Path)
 p.add_argument('--all',action='store_true');a=p.parse_args()
 def path(d):return None if str(d)=='-' else d
 assert not a.all or path(a.private)
 assert not a.thread or a.north
 check(path(a.private),a.public,path(a.original),a.stage,a.north,a.thread,a.all)
