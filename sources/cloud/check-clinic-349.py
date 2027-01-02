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
K='S0955'
TITLE=BOOK='看病（回帖拟题）'
AUTHOR='没事乱溜达'
TID=770684
TARGET=url(TID,8056,8066)
H='82c67b13d5e5e18642b6c08294e890ba13ed9babe3bda68e64f3a0599090da17'
RH='b1ecd832b7fba7b64455f123bd2b212884534f6a262a468c1d6ecb5f98e31dc2'
AH='8e294d6f2ba722cd20db232afb547b8308f5afa7323a52ec21ff668c868c7c20'
SJK='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def mirror(path,b):
 n=['']+subprocess.check_output(['git','-C',path,'show',SJK+':content/9025/770684.md']).decode().splitlines()
 assert n[7522].startswith(AUTHOR+' 于 2018-10-9 20:34:01') and n[7526]=='编一段看病'
 z=packed([n[7528],n[7530]])
 assert z==b.replace('x光'.encode(),'x 光'.encode())
def rows3(b):
 return ['编一段看病']+b.decode().splitlines()[::2]
def moments(b):
 for i,(seg,note)in enumerate(zip(rows3(b),['自述创作，另存于原件与校记','冯元老就医，钱小夕、x光照原字','王局取药回家，形成对照后收束'])):
  yield [K,12383089,8062+2*i,7526+2*i,(2*i-1 if i else '原件题述'),count(seg.encode()),sha(seg.encode()),note,url(TID,8062+2*i,8062+2*i)]
def frames(g,n,b):
 a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
 assert g['tid']==TID and g['post_count']==726 and len(g['posts'])==len(a)==727
 assert g['author']==91311 and all(p['post_time']in n[i] for p,i in zip(g['posts'],a))
 assert [j+1 for j,q in enumerate(g['posts'])if q['post_time'].startswith('2018-10-8 00:01') and q['uid']==g['author']]==[449]
 for u,m,z in [(107140,68,3773),(91311,222,161319)]:
  pp=[q for q in g['posts']if q['uid']==u]
  assert len(pp)==m
  x=norm(''.join(l for q in pp if q['pid']!=12383089 for l in extract(q['content'].encode())))
  assert len(x)==z and longest(norm(b.decode()),x)[2]==4
 for j,msg in {1:'主题作者、题名及双姝怨别称',252:'主帖4538行作钱羽夕',322:'往事如风2002在5484行并用钱羽夕和钱小夕',327:'5536行仅为引用',449:'原发所引主帖作者回帖，以发文时间和7426行指认',465:'同署前次发言',495:'他人讨论',496:'原件，题述及两段短篇',497:'他人讨论',498:'楼主回引题述及首段开头，答一句',499:'短篇作者回复谈现实看病',500:'楼主评论，未续故事',554:'同署议冯元老处境',556:'同署解释所指楼层',600:'同署议艾贝贝出场',601:'主帖作者10060行标全文完'}.items():
  u=g['posts'][j-1];z=a[j-1];last=a[j]-4
  if j in [465,496,499,554,556,600]:assert u['uid']==107140 and n[z].startswith(AUTHOR+' 于 ')
  if j in [1,252,327,449,497,498,500,601]:assert u['uid']==g['author'] and n[z].startswith('adol 于 ')
  if j==496:
   h=u['content'].encode()
   assert u['pid']==12383089 and (z,last)==(8056,8066)
   assert sha(h)==RH and extract(h)==rows3(b)
  yield [K,TID,j,u['pid'],u['post_time'],n[z].split(' 于 ')[0],z,last,sha(u['content'].encode()),msg,url(TID,z,last)]
OPEN="N0023 N0024 N0035 2198 2647 2522 2137 S0418-01 S0418-14 S0378-01 S0802 N0074 2916-05".split()
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PRIV={'S0743':'246'}
OLD=['冯元老的黑化','病患的长龙——十三州县的医疗','临高麻醉医事','百仞总医院地下室中的秘密']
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
  lib=v/'library/临高启明同人底稿总集'
  docs=[r for r in read(lib/'底稿索引.csv')if r['卷号']=='2027']
  assert [x['原序']for x in docs]==[f'{i:02}'for i in range(38)]
  for r in docs:
   z=(lib/r['文件']).read_bytes()
   assert sha(z)==r['SHA256'] and r['作者']=='adol'
   yield one('2027@'+r['原序'],r['篇名'],r['作者'],z)
 if o:
  for k in OLD:
   z=subprocess.check_output(['git','-C',o,'show',BASE+':data/wikitext/'+k+'.txt'])
   yield one('旧页'+k,k,'旧页对照',z)
def check(v,p,o,d,t,r,full,mirrorpath):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('clinic-'+key+'-349.csv'),h)
 prior=evidence('posts','b189a31a43d64d61f937cacbbca155e55ecc744726abda5536b85056861ec7ea')
 parts=evidence('lines','9eaf7037599b50cf1003e0ea342c3d457164945623f85208b207e0a3654fa6a0')
 matches=evidence('project','97ab02ad50d28ffe74a68e81719cb0eab7bc434839f61ae2c409da995ae99a67')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert all(prod[k]['已生成音频']=='是'for k in ('2027','N0024','N0035'))
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-349.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']==AUTHOR and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==184
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',TITLE,'1','3','184',H,TARGET]
 s=b.decode()
 assert len(norm(s))==162 and packed(s.splitlines()[::2])==b
 assert [len(q)for q in s.splitlines()]==[160,0,34]
 assert not re.search('[*□�]|待续|未完|唱|歌',s) and s.endswith('回家了。\n')
 assert '钱小夕'in s and '钱羽夕'not in s and 'x光'in s and sha(packed(rows3(b)))==AH
 same(list(moments(b)),parts)
 anchor,=[q for q in prior if q['发文号']=='12383089']
 assert anchor['原HTML_SHA256']==RH and anchor['署名']==AUTHOR and anchor['来源']==TARGET
 expected=[z for z in matches if z['对照编号'] in OPEN or (v and (z['对照编号']in PRIV or z['对照编号'].startswith('2027@')))or(o and z['对照编号'].startswith('旧页'))]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==56 and max(int(z['最长连续相同字数'])for z in matches)==4
 pr=prod['2027'];assert pr['作品']=='临高的女孩' and '38P' in pr['制作范围']
 e,=[r for r in read(c/'excluded.csv') if r['编号']=='2027']
 assert '38/38' in e['已核范围'] and e['分类']=='F'
 old=[z for z in matches if z['对照编号'].startswith('2027@')]
 assert len(old)==38 and all(z['对照署名']=='adol'for z in old)
 assert '论坛上的一些讨论'in old[-1]['对照选本'] and old[-1]['最长连续相同字数']=='3'
 if t:
  n=md(t,TID);assert [n[8062],n[8064],n[8066]]==rows3(b)
  assert n[8086]=='> 编一段看病' and n[8088].startswith('> '+n[8064][:36])
  assert n[7426][:22]in n[8058] and n[10060]=='（全文完）'
  assert '钱羽夕'in n[4538] and '钱小夕'in n[5484]and '钱羽夕'in n[5484] and n[5536].startswith('>')
  if r:
   g=archive(r,TID);same(list(frames(g,n,b)),prior)
 if mirrorpath:mirror(mirrorpath,b)
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/349'/K
  h=(folder/'12383089.html').read_bytes()
  assert sha(h)==RH and packed(extract(h))==packed(rows3(b))==(folder/'00 存本.txt').read_bytes()
  assert h.count(b'<blockquote>')==1 and b'<img ' not in h
  rec=v/'records/audio'
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   records=(rec/f).read_text()
   assert not any(z in records for z in '编一段看病 冯元老头痛 12383089 兜里揣着感冒药 看病（回帖拟题）'.split()),f
  if full:
   hits,stats=project(b,v,K)
   assert not hits and sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'两段184字核合，对照',len(expected),'组','私存原件已核'if v else'','北朝发文已核'if r else'','镜像已核'if mirrorpath else'','总集3523件已核'if full else'')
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
