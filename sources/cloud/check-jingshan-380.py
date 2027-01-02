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
K='S0962'
TITLE=BOOK='景山逸事（回帖拟题）'
AUTHOR='雷神'
TID=460394
TARGET=url(TID,384,394)
SJK='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
RH='5bc0de7b9d036fd2939300768c1cb43b7b07b75c44043c346c1d30ebe266afe9'
H='508d17176cad7e283b68256032caea9cf5c65d6efb7cbea636505485cbcb0b2e'
def prose(h):
 x=h.decode()
 assert sha(h)==RH and x.count('<div align="left">')==6 and x.count('<blockquote>')==1
 lines=[html.unescape(re.sub('<[^>]*>','',seg)).strip()for seg in re.findall(r'<div align="left">(.*?)</div>',x,re.S)]
 assert len(lines)==6 and lines[2]==''
 return packed([s for s in lines if s])
def mirror(path,b):
 n=['']+subprocess.check_output(['git','-C',path,'show',SJK+':content/9025/460394.md']).decode().splitlines()
 assert n[328].startswith(AUTHOR+' 于 2013-10-10 01:29:29')and 'Alastor'in n[330]and all(t in n[324]for t in ['元老院','澳宋','入宫'])
 assert ''.join(n[336].split())==''.join(b.decode().split())and norm(n[344])==norm(b.decode())[:44]
def moments(b):
 for i,(s,p,note) in enumerate(zip(b.decode().splitlines()[::2],[4,93,177,250,340],['登山，杨洪查照存','衣襟留书，写到及貎均照存','3月18日照存，非史实校定','阻止，原作好象','政协邀问收尾，保留六个半角点'])):
  yield [K,4557349,394,p,p+len(s)-1,336,1+2*i,len(s),sha(s.encode()),note,url(TID,394,394)]
def frames(thread,north,b):
 n=md(north,TID);g=archive(thread,TID)
 a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
 assert g['post_count']==42 and len(a)==len(g['posts'])==43 and g['author']==79396
 assert all(p['post_time']in n[i]for p,i in zip(g['posts'],a))
 assert [q['pid']for q in g['posts']if q['uid']==5960]==[4557349]
 for j,msg in {1:'题主询问元老院报名',2:'读者建议写同人',34:'题主回复',35:'Alastor答题主，第380行提出澳宋皇宫伏笔',36:'雷神回引第35条，去引后五段',37:'回引开头44个归一字，另加短评',43:'题主另帖，非本篇'}.items():
  u=g['posts'][j-1];z=a[j-1];last=a[j]-4 if j<len(a)else len(n)-4
  if j==35:assert u['pid']==4557132 and 'pid=4556041&' in u['content']
  if j==36:
   h=u['content'].encode()
   assert u['pid']==4557349 and(z,last)==(384,394)and sha(h)==RH and b'pid=4557132&'in h and prose(h)==b
  if j==37:assert u['pid']==4557944 and 'pid=4557349&'in u['content']
  yield [K,TID,j,u['pid'],u['post_time'],n[z].split(' 于 ')[0],z,last,sha(u['content'].encode()),msg,url(TID,z,last)]
OPEN="2346 2863 N0027 S0102 2568 S0594-02 S0129 S0244 N0015 2300 2347".split()
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PRIV={'2505':'085','S0594':'028','2344':'096','2345':'048'}
OLD=['李小娘脱险记','崇祯七年的某天','崇祯喋血复仇记','飞机袭杀崇祯,大明王朝终结','崇祯的镇国利器---大髡铳','崇祯讨髡诏','澳宋军队攻陷伪明首都！伪明皇帝朱由检向我大宋皇帝马千瞩投降！','大明崇祯年见闻录']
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
  if not any(t in line for t in [b'5960',b'4557349','杨洪查'.encode(),'朱由检，你对政协'.encode()]):continue
  g=json.loads(line);tid=g['tid'];owner=g['author']==5960
  for j,q in enumerate(g['posts'],1):
   if any(t in q['content']for t in ['pid=4557349&','杨洪查','朱由检，你对政协']):anchors.add((tid,j,q['pid']))
   if q['uid']!=5960:continue
   u[tid]+=1
   x=norm(''.join(extract(q['content'].encode())))
   y=norm(re.sub('<[^>]*>','',q['content']))
   m=longest(s,x)[2];n=longest(s,y)[2];pid=q['pid']
   if max(m,n)>=5 or tid in [460394,444551] or re.search('景山|政协|崇祯|寿皇亭|朱由检|京师|太监',x):
    why='本篇'if pid==4557349 else '同署对照'
    rows.append([K,tid,'是'if owner else'否',j,pid,q['post_time'],m,n,sha(q['content'].encode()),why])
 assert anchors=={(460394,36,4557349),(460394,37,4557944)} and len(u)==107 and sum(u.values())==155
 return sorted(rows,key=lambda r:(r[1],r[3]))
def check(v,p,o,d,t,r,full,mirrorpath):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('jingshan-'+key+'-380.csv'),h)
 prior=evidence('posts','fe703beb46a27cd2d1c9961ca487c6f4780bdf9c0ca2936daeb37fce51b6902f')
 parts=evidence('lines','ebee9319b60eff375106399523cc73d2b3eb5cb4d499bf224ff5566130fab830')
 matches=evidence('project','05dee7f020251cdc0a683698d9bd3dd971fd9a52e5d96c68db478556955ffc98')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert all(prod[k]['已生成音频']=='是'for k in ('2346','2863','N0027'))
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-380.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']==AUTHOR and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==368
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',TITLE,'1','9','368',H,TARGET]
 s=b.decode().strip();l=s.splitlines()[::2]
 assert len(norm(s))==331 and packed(l)==b and TITLE not in s and [len(z)for z in l]==[86,81,69,86,46]
 assert l[1][6:8]=='写到'and l[1][28]=='貎'and l[2].startswith('3月18日')and l[3][65:67]=='好象'
 assert len(set(l))==5 and s.count('杨洪查')==3 and s.endswith('你对政协感兴趣吗......')
 assert not re.search('[*□�]|待续|未完|唱|Alastor|元老院',s)
 same(list(moments(b)),parts)
 anchor,=[q for q in prior if q['发文号']=='4557349']
 assert anchor['原HTML_SHA256']==RH and anchor['署名']==AUTHOR and anchor['来源']==TARGET
 expected=[z for z in matches if z['对照编号']in OPEN or(v and z['对照编号']in PRIV)or(o and z['对照编号'].startswith('旧页'))]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==23 and max(int(z['最长连续相同字数'])for z in matches)==6
 author=evidence('author','bf8bf1b10f756fe9b5ee01e2fa709dd2ed5f9b5c96124a11f8ea4cf3a628b1e5')
 assert len(author)==3 and [z['发文号']for z in author if max(int(z[a])for a in ['去引最长同文','含引最长同文'])>5]==['4557349']
 assert any(z['题名']=='景山逸事（检索描述）'and'S0277'in z['结论']for z in read(c/'search-087.csv'))
 if t:
  n=md(t,TID);assert n[384].startswith(AUTHOR+' 于 ')and '元老院'in n[16]and '同人'in n[22]
  assert all(z in n[380]for z in ['入宫','元老院','澳宋'])and 'Alastor'in n[386]and '澳宋'not in n[390]
  assert n[398].startswith('父慈子孝李元昊') and norm(n[402])==norm(s)[:44]
  assert ''.join(n[394].split())==''.join(s.split())
  for q,z in zip(parts,l):assert n[394][int(q['原起列'])-1:int(q['原止列'])]==z
  if r:
   same(list(frames(r,t,b)),prior)
   if full:same(byauthor(r,b),author)
 if mirrorpath:mirror(mirrorpath,b)
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/380'/K
  for pid,pred in [('4557132','4556041'),('4557349','4557132'),('4557944','4557349')]:
   h=(folder/(pid+'.html.txt')).read_bytes()
   assert sha(h)==next(q['原HTML_SHA256']for q in prior if q['发文号']==pid)
   assert ('pid='+pred+'&').encode()in h
   if pid=='4557349':assert prose(h)==b==(folder/'00 存本.txt').read_bytes()and b'<img 'not in h.split(b'</blockquote>')[-1]
   if pid=='4557132':assert all(z in h.decode()for z in ['澳宋','元老院','入宫'])
  rec=v/'records/audio'
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   records=(rec/f).read_text()
   assert not any(z in records for z in ['景山逸事','4557349','杨洪查','朱由检，你对政协']),f
  if full:
   hits,stats=project(b,v,K)
   assert not hits and sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'五段368字核合，对照',len(expected),'组','原发与回引已核'if v else'','北朝发文已核'if r else'','镜像已核'if mirrorpath else'','总集3523件已核'if full else'')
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
