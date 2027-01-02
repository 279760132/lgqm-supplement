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
K='S0951'
TITLE='乌德接见芳草地毕业生'
BOOK=TITLE+'（回帖拟题）'
AUTHOR='人畜无害小白免'
TID=765621
TARGET=url(TID,36,38)
H='d18faaf668dd879710314bb27ca13e027c6ed4ddd2a56da6b63cb2de5b5f2200'
RH='eda631a3e1d0eb6d6fa8d6f16ceea9d151f29b410bcc2c366e54703d1900dc5a'
OPEN='S0836 S0783 S0784 S0785 S0796 S0805 S0806 S0807 S0808 S0890 S0894 S0933 S0935 2854 S0668 F11 2789-02'.split()
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PRIV={'2045':'170','2692':'100'}
OLD=['传统版澳宋政治笑话','伪明政治笑话','住房革命！为了广大元老的利益向萧主任开炮！！','澳宋政治笑话集','澳宋笑话数则']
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
  docs=[r for r in read(lib/'底稿索引.csv')if r['卷号']in ['2016','2814']]
  assert len(docs)==38
  for j,r in enumerate(docs,1):
   z=(lib/r['文件']).read_bytes()
   assert sha(z)==r['SHA256']
   yield one(f"{r['卷号']}@{j}",r['篇名'],r['作者'],z)
 if o:
  for k in OLD:
   z=subprocess.check_output(['git','-C',o,'show',BASE+':data/wikitext/'+k+'.txt'])
   if k==OLD[2]:
    l=['']+z.decode().splitlines()
    assert AUTHOR in l[7] and '679995'in l[8]and '梦回汉唐我为尊'in l[10]and '4912335508'in l[11]
   yield one('旧页'+k,k,'旧页对照',z)
def moments(b):
 s=b.decode().strip()
 for i,(start,end,note)in enumerate([(1,19,'时间、地点和人物'),(20,68,'第一名毕业生'),(69,111,'第二名毕业生'),(112,162,'第三名毕业生，末句收束')],1):
  seg=s[start-1:end]
  yield [K,12084522,i,start,end,len(seg),sha(seg.encode()),note,TARGET]
def frames(g,n,b):
 a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
 assert g['tid']==TID and g['post_count']==161 and len(g['posts'])==len(a)==162
 assert all(p['post_time']in n[i] for p,i in zip(g['posts'],a))
 assert [i for i,p in enumerate(g['posts'],1)if p['uid']==103105]==[4]
 for j,msg in {3:'他人前帖，另论人才安排',4:'同人短篇，全文仅此一楼',5:'他人后帖，讨论归化民政策'}.items():
  u=g['posts'][j-1];z=a[j-1];last=a[j]-4
  if j==4:
   assert u['pid']==12084522 and n[z].startswith(AUTHOR+' 于 ')and (z,last)==(36,38)
   assert sha(u['content'].encode())==RH and packed(extract(u['content'].encode()))==b
  yield [K,TID,j,u['pid'],u['post_time'],n[z].split(' 于 ')[0],z,last,sha(u['content'].encode()),msg,url(TID,z,last)]
def check(v,p,o,d,t,r,full):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('uniform-'+key+'-341.csv'),h)
 prior=evidence('posts','45b35509b13cf945df93b4c5c46f044d3934a18cfd05fc0457ed2e5813b89e86')
 parts=evidence('lines','08d18055a04960f0141cdd261a5b9048e2475fe81ac457abb5d58b6ff67bdd72')
 matches=evidence('project','d56d2d2efedda6cad14622a75871be958ecfc978ed31d41db4415aa21699aaf6')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert all(prod[k]['已生成音频']=='是'for k in ('2016','2814','S0784','S0785'))
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-341.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']==AUTHOR and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==162
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',TITLE,'1','1','162',H,TARGET]
 s=b.decode().strip();assert packed([s])==b and len(s)==162 and len(norm(s))==139
 assert s.count('“')==s.count('”')==3 and s.count('；')==5 and s.count('一身制服')==3
 assert [x.start()+1 for x in re.finditer('规划民',s)]==[24,73,121]
 assert [x.start()+1 for x in re.finditer('乌德',s)]==[9,32,37,81,86,129,134]
 assert not re.search('[*□�]|待续|未完|唱|歌',s)
 same(list(moments(b)),parts)
 assert prior[1]['原HTML_SHA256']==RH and prior[1]['来源']==TARGET and prior[1]['发文号']=='12084522'
 expected=[z for z in matches if z['对照编号']in OPEN or (v and (z['对照编号'].startswith(('2016@','2814@'))or z['对照编号']in PRIV))or(o and z['对照编号'].startswith('旧页'))]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==62 and max(int(z['最长连续相同字数'])for z in matches)==4
 if t:
  n=md(t,TID);assert n[38].endswith(s) and '16:19 编辑'in n[38]
  if r:
   g=archive(r,TID);same(list(frames(g,n,b)),prior)
   related=archive(r,679995);assert related['author']==g['posts'][3]['uid']
   assert related['posts'][0]['pid']==9378730 and related['posts'][1]['pid']==9399722
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/341'/K
  h=(folder/'12084522.html').read_bytes()
  assert sha(h)==RH and packed(extract(h))==b==(folder/'00 存本.txt').read_bytes()
  assert h.count(b'<img ')==1 and b'smilieid="41"'in h and b'alt=""'in h
  rec=v/'records/audio'
  x=[z for z in read(rec/'八部制作清单.csv')if z['卷号']=='2814']
  assert len(x)==51 and all(AUTHOR in z['作者']and'梦回汉唐我为尊'in z['作者']for z in x)
  assert len([z for z in read(rec/'逐集视频.csv')if z['卷号']=='2016'])==32
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   records=(rec/f).read_text()
   assert not any(z in records for z in '乌德接见 邬德接见 接见芳草地毕业生 给你一身制服 12084522'.split()),f
  if full:
   hits,stats=project(b,v,K)
   assert not hits and sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'全文一段162字核合，对照',len(expected),'组','私存原件已核'if v else'','北朝发文已核'if r else'','总集3523件已核'if full else'')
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
