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
K='S0954'
TITLE=BOOK='澳宋名菜——辣的跳'
AUTHOR='netmousexhxh'
TID=612184
TARGET=url(TID,1762,1774)
H='f1d82d71c0bf9363499cbcb5c06ccbc77bac903457415a3a6b6b050058f69001'
RH='603557dc8048cf9dc62155df7f0b4d7ee6d9dbb614468d4628a82195716f3add'
def moments(b):
 for i,(seg,note)in enumerate(zip(b.decode().splitlines()[::2],['原题，保留原字“的”','广州大世界陶陶居及设宴规矩','食客尝辣、解困、食尽，末句收束'])):
  yield [K,7499883,1770+2*i,1516+2*i,1+2*i,len(seg),sha(seg.encode()),note,url(TID,1770+2*i,1770+2*i)]
def frames(g,n,b):
 a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
 assert g['tid']==TID and g['post_count']==383 and len(g['posts'])==len(a)==381
 assert all(p['post_time']in n[i] for p,i in zip(g['posts'],a))
 names={121:'宴席价格',124:'价格措辞',141:'原题及两段完整叙事',145:'答口味',152:'再答口味',155:'答菜品背景',156:'谈香料',158:'谈烹饪',163:'转论设定',166:'另议',167:'再论设定',170:'另议',314:'店主少爷内心独白，异事不并'}
 assert [i for i,p in enumerate(g['posts'],1)if p['uid']==143]==list(names)
 for j,msg in sorted({**names,126:'本篇所引洪璜楠回帖，只存引文位置',140:'前帖，谈勋章',142:'后帖，谈广告语',144:'洪璜楠引题问味，非第二版'}.items()):
  u=g['posts'][j-1];z=a[j-1];last=a[j]-4
  if j in names:assert n[z].startswith(AUTHOR+' 于 ')
  if j==126:assert u['pid']==7498886
  if j==141:
   h=u['content'].encode()
   assert u['pid']==7499883 and (z,last)==(1762,1774)
   assert sha(h)==RH and packed(extract(h))==b and b'pid=7498886' in h
  yield [K,TID,j,u['pid'],u['post_time'],n[z].split(' 于 ')[0],z,last,sha(u['content'].encode()),msg,url(TID,z,last)]
SJK='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def mirror(path,b):
 n=['']+subprocess.check_output(['git','-C',path,'show',SJK+':content/9025/612184.md']).decode().splitlines()
 assert n[1510].startswith(AUTHOR+' 于 2015-9-6 14:50:39')
 z=packed([n[1516],n[1518],n[1520]])
 assert sha(z)=="fe4d3351c5c0b0873f188617b74a9fda7e02d1e9362ff4a6e75784e28f90189b"
 assert z==b.replace(b'5000',b'5000 ')
OPEN="2154 2489 N0078 S0240-1 S0240-4 2745 2746 S0641 S0742 2359 2183 2291".split()
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PRIV={'2123':'023','2368':'027','S0911':'164'}
OLD=['临高的美食家——安叛元老的投名状','元老食堂','从螺丝钉开始!——澳宋标准史话系列','最近看的郁闷，写个关于度量衡的同人吧','大世界的照相馆','广州大世界2','舌尖上的澳宋2：星八克','舌尖上的澳宋3：必胜客','舌尖上的澳宋_2_螺蛳粉','舌尖上的澳宋：德州扒鸡']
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
 s=norm(b.decode());u=collections.Counter();hits=[]
 words={s[i:i+10] for i in range(len(s)-9)}
 for line in gzip.open(source):
  if not re.search(br'"uid"\s*:\s*143\b',line):continue
  g=json.loads(line)
  for x in g['posts']:
   if x['uid']!=143:continue
   y=norm(''.join(extract(x['content'].encode())))
   u[g['tid']]+=1
   if any(y[i:i+10]in words for i in range(len(y)-9)) or re.search('蛙腿|辣的跳|辣得跳|澳宋名菜|川蜀之士|陶陶居|名菜',y):hits.append((x['pid'],g['tid'],len(y)))
 assert (sum(u.values()),len(u),hits)==(783,415,[(7499883,612184,236)])
def check(v,p,o,d,t,r,full,mirrorpath):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('banquet-'+key+'-347.csv'),h)
 prior=evidence('posts','699fc3d373ccff7d12595b8c1c21f92f5cd596614cfe4c25195e5728f0fdb00b')
 parts=evidence('lines','7bd2558d607573209ecaf0298b6a0861332d0e6fb6e409716bfaa540a0d3c2c9')
 matches=evidence('project','a8d72bc88a53cd6f66e47714f0ea5bdb60fc087a5067fad104b3167091f7b421')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert all(prod[k]['已生成音频']=='是'for k in ('N0078','2359'))
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-347.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']==AUTHOR and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==272
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',TITLE,'1','5','272',H,TARGET]
 s=b.decode()
 assert s.splitlines()[0]==TITLE and len(norm(s))==236 and packed(s.splitlines()[::2])==b
 assert [len(q)for q in s.splitlines()]==[9,0,150,0,113]
 assert not re.search('[*□�]|待续|未完|唱|歌',s) and s.endswith('合水火相克之理。\n')
 same(list(moments(b)),parts)
 anchor,=[q for q in prior if q['发文号']=='7499883']
 assert anchor['原HTML_SHA256']==RH and anchor['署名']==AUTHOR and anchor['来源']==TARGET
 expected=[z for z in matches if z['对照编号'] in OPEN or (v and z['对照编号']in PRIV)or(o and z['对照编号'].startswith('旧页'))]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==25 and max(int(z['最长连续相同字数'])for z in matches)==5
 if t:
  n=md(t,TID);assert packed([n[1770],n[1772],n[1774]])==b
  assert n[1808]=='> '+TITLE and n[1810].startswith('> '+n[1772][:36])
  if r:
   g=archive(r,TID);same(list(frames(g,n,b)),prior)
   if full:byauthor(r,b)
 if mirrorpath:mirror(mirrorpath,b)
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/347'/K
  h=(folder/'7499883.html').read_bytes()
  assert sha(h)==RH and packed(extract(h))==b==(folder/'00 存本.txt').read_bytes()
  assert h.count(b'<blockquote>')==1 and b'pid=7498886' in h and b'<img ' not in h
  rec=v/'records/audio'
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   records=(rec/f).read_text()
   assert not any(z in records for z in '澳宋名菜 辣的跳 辣得跳 川蜀之士自号怕不辣 7499883'.split()),f
  if full:
   hits,stats=project(b,v,K)
   assert not hits and sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'原题与两段共272字核合，对照',len(expected),'组','私存原件已核'if v else'','北朝发文已核'if r else'','镜像已核'if mirrorpath else'','总集3523件已核'if full else'')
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
