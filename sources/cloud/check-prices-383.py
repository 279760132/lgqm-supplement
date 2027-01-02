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
K='S0963'
TITLE=BOOK='副食品要涨价（回帖拟题）'
AUTHOR='项天鹰'
TID=791305
TARGET=url(TID,378,386)
SJK='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
H='2cde9095f8f2480f59fb797b99927d85b6e1c8ca307a7a0365b7e713778d02c1'
RH='ee0c1f62e5566626004792ab59fd01c11fc2706f827bb365a21fe5d5785d29c6'
def mirror(path,b):
 n=['']+subprocess.check_output(['git','-C',path,'show',SJK+':content/9025/791305.md']).decode().splitlines()
 assert n[330].startswith(AUTHOR+' 于 2019-1-25 17:21:02')and '广州部分'in n[88]
 assert packed(n[332:339:2])==b.replace(b'30%',b' 30%')
def moments(b):
 for i,(s,note)in enumerate(zip(b.decode().splitlines()[::2],['传闻与囤货，袁舒知、德隆照录','追问，三组对话','次日处决，注意受众','第三天价格公布，镜像百分数前多一空格'])):
  yield [K,12859765,380+i*2,332+i*2,1+2*i,len(s),sha(s.encode()),note,url(TID,380+i*2,380+i*2)]
def frames(thread,north,b):
 n=md(north,TID);g=archive(thread,TID)
 a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
 assert g['post_count']==62 and len(a)==len(g['posts'])==63 and g['author']==109993
 assert all(p['post_time']in n[i]for p,i in zip(g['posts'],a))
 for j,msg in {1:'作者问银元兑换',5:'作者谈广州部分拟写涨价',30:'作者讨论市价',31:'卖菜议价小品，另帖不续接',32:'四段一篇',33:'读者评论',35:'回引本篇开头44字',38:'作者回到货币议论',39:'作者再论广州物价',53:'作者回复他人'}.items():
  u=g['posts'][j-1];z=a[j-1];last=a[j]-4
  if j not in (33,35):assert u['uid']==109993 and n[z].startswith(AUTHOR+' 于 ')
  if j==32:
   h=u['content'].encode()
   assert u['pid']==12859765 and(z,last)==(378,386)and sha(h)==RH and b'<blockquote' not in h and packed(extract(h))==b
  if j==35:assert u['pid']==12860559 and '二大妈喊了一嗓子'in u['content']
  yield [K,TID,j,u['pid'],u['post_time'],n[z].split(' 于 ')[0],z,last,sha(u['content'].encode()),msg,url(TID,z,last)]
OPEN="N0098 F11 S0783 S0784 S0785 S0805 S0806 S0807 S0594-02 S0919 S0935 2594".split()
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PRIV={'2554':'086','S0726':'126'}
OLD=['传统版澳宋政治笑话','澳宋政治笑话集','伪明政治笑话','海幢钟声','澳宋野史系列','元老院的黑历史']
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
  if not any(t in line for t in [b'109993',b'12859765','二大妈'.encode(),'副食品要涨价'.encode()]):continue
  g=json.loads(line);tid=g['tid'];owner=g['author']==109993
  for j,q in enumerate(g['posts'],1):
   if any(t in q['content']for t in ['pid=12859765&','二大妈','副食品要涨价']):anchors.add((tid,j,q['pid']))
   if q['uid']!=109993:continue
   u[tid]+=1
   x=norm(''.join(extract(q['content'].encode())))
   y=norm(re.sub('<[^>]*>','',q['content']))
   m=longest(s,x)[2];n=longest(s,y)[2];pid=q['pid']
   if max(m,n)>=7 or pid==12853696 or re.search('二大妈|袁舒知|物价局|副食品',x):
    why='本篇'if pid==12859765 else '同署对照'
    rows.append([K,tid,'是'if owner else'否',j,pid,q['post_time'],m,n,sha(q['content'].encode()),why])
 assert anchors=={(791305,32,12859765),(791305,35,12860559)} and len(u)==159 and sum(u.values())==511
 return sorted(rows,key=lambda r:(r[1],r[3]))
def check(v,p,o,d,t,r,full,mirrorpath):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('prices-'+key+'-383.csv'),h)
 prior=evidence('posts','95551b40619c87653117826b7d65032fbe7ec69a1aaffaf7e5055fa8a2d1fa5a')
 parts=evidence('lines','f7dbb29e3b9158c5957f33e530cfa71761db22c8ffc7faa2831f9107308b88b3')
 matches=evidence('project','ee491182b4c14dd93db724f558039c1868b11eb5f236ce6bab2ec6596aebc400')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert all(prod[k]['已生成音频']=='是'for k in ('N0098','S0784','S0785','S0805','S0807'))
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-383.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']==AUTHOR and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==250
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',TITLE,'1','7','250',H,TARGET]
 s=b.decode().strip();l=s.splitlines()[::2]
 assert len(norm(s))==204 and packed(l)==b and TITLE not in s and [len(z)for z in l]==[114,104,17,15]
 assert l[0][29:32]=='袁舒知' and l[0][46:48]=='德隆' and l[3].endswith('上调30%。')
 assert len(set(l))==4 and s.count('“')==s.count('”')==4
 assert not re.search('[*□�]|待续|未完|唱',s)
 same(list(moments(b)),parts)
 anchor,=[q for q in prior if q['发文号']=='12859765']
 assert anchor['原HTML_SHA256']==RH and anchor['署名']==AUTHOR and anchor['来源']==TARGET
 expected=[z for z in matches if z['对照编号']in OPEN or(v and z['对照编号']in PRIV)or(o and z['对照编号'].startswith('旧页'))]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==20 and max(int(z['最长连续相同字数'])for z in matches)==5
 author=evidence('author','44355bbbbfa79210164ab5e00579c902d56185708cee0b93ec2f2caa5c4d8681')
 assert [z['发文号']for z in author if max(int(z[a])for a in ['去引最长同文','含引最长同文'])>14]==['12859765']
 if t:
  n=md(t,TID);assert n[378].startswith(AUTHOR+' 于 ')and '广州部分'in n[96] and '涨价'in n[96]
  assert packed(n[380:387:2])==b and longest(norm(s),norm(n[410]))==(0,17,44)
  if r:
   same(list(frames(r,t,b)),prior)
   if full:same(byauthor(r,b),author)
 if mirrorpath:mirror(mirrorpath,b)
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/383'/K
  for pid in ['12853696','12859765','12860559']:
   h=(folder/(pid+'.html.txt')).read_bytes()
   assert sha(h)==next(q['原HTML_SHA256']for q in prior if q['发文号']==pid)
   if pid=='12859765':assert packed(extract(h))==b==(folder/'00 存本.txt').read_bytes()and b'<img 'not in h
  other=(v/'cloud/126/S0726/02 整理正文.txt').read_text().splitlines()
  assert '袁舒知'in other[420]and '物价'in other[420]and '袁舒知'in other[446]and '二大妈'not in ''.join(other)
  rec=v/'records/audio'
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   records=(rec/f).read_text()
   assert not any(z in records for z in ['副食品要涨价','12859765','二大妈','黄酱一被窝']),f
  if full:
   hits,stats=project(b,v,K)
   assert not hits and sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'四段250字核合，对照',len(expected),'组','原发与回引已核'if v else'','北朝发文已核'if r else'','镜像已核'if mirrorpath else'','总集3523件已核'if full else'')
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
