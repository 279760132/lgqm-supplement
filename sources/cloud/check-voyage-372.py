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
K='S0960'
TITLE=BOOK='传说中的“美洲”（回帖拟题）'
AUTHOR='月影挽歌'
TID=40001
TARGET=url(TID,528,540)
SJK='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
H='1d15c955a917de8d77506142ff843ebc8a93239a39c321ff5ed2dc379b5f9e9a'
RH='f94e3b89036e90307ff05848a4d47b30131dadb5c0a915f7666cede1dbf81652'
def mirror(path,b):
 n=['']+subprocess.check_output(['git','-C',path,'show',SJK+':content/9025/040001.md']).decode().splitlines()
 assert n[440].startswith(AUTHOR+' 于 2012-5-25 11:53:52')and '11:56 编辑'in n[442]and 'wanghrobin'in n[444]and '南极洲'in n[446]
 assert packed([n[448]])==b and n[758][2:20]==n[448][:18] and '妙'in n[760]
def moments(b):
 seg,=b.decode().splitlines()
 yield [K,818783,540,448,1,len(seg),sha(seg.encode()),'抵达、观察、返航。第137至138字“一只”照存。五对引号、末尾四个省略号字符原样。',url(TID,540,540)]
def frames(thread,north,b):
 n=md(north,TID);g=archive(thread,TID)
 a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
 assert g['post_count']==98 and len(a)==len(g['posts'])==99 and g['author']==7123
 assert all(p['post_time']in n[i]for p,i in zip(g['posts'],a))
 assert [q['pid']for q in g['posts']if q['uid']==5041]==[818783]
 for j,msg in {1:'主题首发，非本篇',36:'被引原帖，问误航',37:'他人续谈船型',38:'他人回引，非故事',39:'唯一同署发文，530编辑，533至536为回引，540为独立一段',40:'另答第36帖',41:'对第40帖回应',69:'回引第39帖开头，余一字及表情'} .items():
  u=g['posts'][j-1];z=a[j-1];last=a[j]-4
  if j==39:
   h=u['content'].encode()
   assert u['pid']==818783 and (z,last)==(528,540)and sha(h)==RH and b'pid=818548&'in h and packed(extract(h))==b
  if j==69:assert u['pid']==822199 and 'pid=818783&'in u['content'] and '妙'in n[904]
  yield [K,TID,j,u['pid'],u['post_time'],n[z].split(' 于 ')[0],z,last,sha(u['content'].encode()),msg,url(TID,z,last)]
OPEN="N0085 2733 2682 S0161-01".split()
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PRIV={'S0747':'009','2773':'198','2234':'213'}
OLD=['蓬莱（美洲）纪事','美洲殖民简史','移籍的探险家','蓬莱-1631演习','美洲独立运动成功的深刻原因']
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
  count2013=0
  for row in read(lib/'底稿索引.csv'):
   if row['卷号']!='2013' or not row['文件']:continue
   z=(lib/row['文件']).read_bytes()
   assert sha(z)==row['SHA256']
   count2013+=1
   yield one(f'2013@{count2013:03}',row['篇名'],row['作者'],z)
 if o:
  for k in OLD:
   z=subprocess.check_output(['git','-C',o,'show',BASE+':data/wikitext/'+k+'.txt'])
   yield one('旧页'+k,k,'旧页对照',z)
def byauthor(source,b):
 import collections
 u=collections.Counter();rows=[];s=norm(b.decode());anchors=set()
 for line in gzip.open(source):
  if not any(t in line for t in [b'5041',b'818783','归化民探险队船长'.encode(),'前白后黑的统一军服'.encode()]):continue
  g=json.loads(line);tid=g['tid'];owner=g['author']==5041
  for j,q in enumerate(g['posts'],1):
   if any(t in q['content']for t in ['pid=818783&','归化民探险队船长','前白后黑的统一军服']):anchors.add((tid,j,q['pid']))
   if q['uid']!=5041:continue
   u[tid]+=1
   x=norm(''.join(extract(q['content'].encode())))
   y=norm(re.sub('<[^>]*>','',q['content']))
   m=longest(s,x)[2];n=longest(s,y)[2];pid=q['pid']
   why='本篇'if pid==818783 else '同署别帖'
   rows.append([K,tid,'是'if owner else'否',j,pid,q['post_time'],m,n,sha(q['content'].encode()),why])
 assert anchors=={(40001,39,818783),(40001,69,822199)} and len(u)==sum(u.values())==4
 return sorted(rows,key=lambda r:(r[1],r[3]))
def check(v,p,o,d,t,r,full,mirrorpath):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('voyage-'+key+'-372.csv'),h)
 prior=evidence('posts','66a5244b48b415d98a493c7884095652bab7e476362eb63c3a8683735fd871ac')
 parts=evidence('lines','22d1dfe82a6e9d30758a664ac485842543acf6da0228c9b898fb57d0a562f56e')
 matches=evidence('project','4d12a27474ff9a24e6e982ac854915c8ad1d22e885f544c31c50e18d46ff640e')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert all(prod[k]['已生成音频']=='是'for k in ('2013','2682','N0085'))
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-372.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']==AUTHOR and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==193
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',TITLE,'1','1','193',H,TARGET]
 s=b.decode().strip()
 assert len(norm(s))==166 and packed([s])==b and TITLE not in s
 assert len(s)==193 and s.count('“')==s.count('”')==5 and s[136:138]=='一只'
 assert s.endswith('等待元老院的新指示…………') and '下令返航'in s
 assert not re.search('[*□�]|待续|未完|唱|wanghrobin|企鹅|南极',s)
 same(list(moments(b)),parts)
 anchor,=[q for q in prior if q['发文号']=='818783']
 assert anchor['原HTML_SHA256']==RH and anchor['署名']==AUTHOR and anchor['来源']==TARGET
 expected=[z for z in matches if z['对照编号']in OPEN or(v and(z['对照编号']in PRIV or z['对照编号'].startswith('2013@')))or(o and z['对照编号'].startswith('旧页'))]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==len({z['对照编号']for z in matches})==126 and max(int(z['最长连续相同字数'])for z in matches)==4
 book=[z for z in matches if z['对照编号'].startswith('2013@')]
 assert len(book)==114 and len({z['对照SHA256']for z in book})==107
 author=evidence('author','f41f0479a69835aa7415327fd4c8951569350cf0b6b5b66e09ecf432db890650')
 assert len(author)==4 and [z['发文号']for z in author if max(int(z[a])for a in ['去引最长同文','含引最长同文'])>1]==['818783']
 if t:
  n=md(t,TID);assert packed([n[540]])==b and n[528].startswith(AUTHOR+' 于 ')
  assert '11:56 编辑'in n[530]and 'wanghrobin'in n[502]and n[536][2:]==n[504]and '南极洲'in n[504]
  assert n[900][2:26]==n[540][:24]and n[904].startswith('妙')
  if r:
   same(list(frames(r,t,b)),prior)
   if full:same(byauthor(r,b),author)
 if mirrorpath:mirror(mirrorpath,b)
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/372'/K
  h=(folder/'818783.html.txt').read_bytes()
  assert sha(h)==RH and packed(extract(h))==b==(folder/'00 存本.txt').read_bytes()
  assert h.count(b'<blockquote')==1 and b'pid=818548&' in h and b'back.gif'in h and b'<img ' not in h.split(b'</blockquote>')[-1]
  rec=v/'records/audio'
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   records=(rec/f).read_text()
   assert not any(z in records for z in ['月影挽歌','818783','归化民探险队船长','前白后黑的统一军服','传说中的“美洲”']),f
  episodes={int(row['分P']):row['标题']for row in read(rec/'逐集视频.csv')if row['卷号']=='2013'}
  assert sorted(episodes)==list(range(1,92))and all('太平洋上的满天星'in episodes[i]for i in (88,89,90))
  if full:
   hits,stats=project(b,v,K)
   assert not hits and sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'一段193字核合，对照',len(expected),'组','私存原件已核'if v else'','北朝发文已核'if r else'','镜像已核'if mirrorpath else'','总集3523件已核'if full else'')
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
