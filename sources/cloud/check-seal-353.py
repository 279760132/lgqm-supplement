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
K='S0956'
TITLE=BOOK='澳宋元老传闻一则'
AUTHOR='残暴射血麦克兰'
TID=565327
TARGET=url(TID,528,552)
H='8117c054b8c8abb7a7efe1444a2f3647ce8c3da496ab7540d26f9f290eed04f9'
RH='d59ca08be18e6188e449f9ec91e7b05720f3b6fa5c5c44f7d0c681f8815c2295'
def moments(b):
 for i,(seg,note)in enumerate(zip(b.decode().splitlines()[::2],['原题','交代元老院与印信','印信形制','佩带方法','示印，宽带照原字','风闻二字是文内过渡','对示印的误解，含性羞辱','时地转换，接续前述传闻','冲突升级，含屠杀','诘问','回答，战战照原字','刑罚结语，含性暴力暗示'])):
  yield [K,6164598,530+2*i,446+2*i,1+2*i,len(seg),sha(seg.encode()),note,url(TID,530+2*i,530+2*i)]
def frames(g,n,b):
 a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
 assert g['tid']==TID and g['post_count']==85 and len(g['posts'])==len(a)==86
 assert all(p['post_time']in n[i] for p,i in zip(g['posts'],a))
 assert [i for i,p in enumerate(g['posts'],1)if p['uid']==4120]==[41]
 for j,msg in {40:'前帖，讨论印信定价',41:'原题及十一段完整短篇',42:'主题作者回复价格问题'}.items():
  u=g['posts'][j-1];z=a[j-1];last=a[j]-4
  if j==41:
   h=u['content'].encode()
   assert u['pid']==6164598 and (z,last)==(528,552) and n[z].startswith(AUTHOR+' 于 ')
   assert sha(h)==RH and packed(extract(h))==b and b'<blockquote'not in h
  yield [K,TID,j,u['pid'],u['post_time'],n[z].split(' 于 ')[0],z,last,sha(u['content'].encode()),msg,url(TID,z,last)]
SJK='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def mirror(path,b):
 n=['']+subprocess.check_output(['git','-C',path,'show',SJK+':content/9025/565327.md']).decode().splitlines()
 assert n[444].startswith(AUTHOR+' 于 2014-10-16 15:21:17')
 assert packed(n[446:469:2])==b
OPEN="2594 2901 S0668 S0783 S0784 S0785 S0796 S0802 S0805 S0806 S0807 S0808 S0894 F11 S0951".split()
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PRIV={'2529':'090'}
OLD=['《临高启明》原创笑话','传统版澳宋政治笑话','伪明政治笑话','大明军队笑话集','澳宋政治笑话集','澳宋笑话数则','澳宋野史系列']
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
  if not re.search(br'"uid"\s*:\s*4120\b',line):continue
  g=json.loads(line)
  for x in g['posts']:
   if x['uid']!=4120:continue
   y=norm(''.join(extract(x['content'].encode())))
   u[g['tid']]+=1
   if any(y[i:i+10]in words for i in range(len(y)-9)) or re.search('印信|印章|元老传闻|解衣宽带|战战小虫|传闻一则',y):hits.append((x['pid'],g['tid'],len(y)))
 assert (sum(u.values()),len(u),hits)==(10,9,[(6164598,565327,191)])
def check(v,p,o,d,t,r,full,mirrorpath):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('seal-'+key+'-353.csv'),h)
 prior=evidence('posts','44821bcd74f35f7a134719c36d65ffd6a3e3d2b501af391769d3e5c2d459fe39')
 parts=evidence('lines','6a6ff03bad32585a0672956cdf0025efbfe0e0164b90cd3924d95163b386dbef')
 matches=evidence('project','bd49d1211d2f450ad82786fac889bae9262e315155dc308eb6edf510555b0750')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert all(prod[k]['已生成音频']=='是'for k in ('S0784','S0785'))
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-353.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']==AUTHOR and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==223
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',TITLE,'1','23','223',H,TARGET]
 s=b.decode()
 assert s.splitlines()[0]==TITLE and len(norm(s))==191 and packed(s.splitlines()[::2])==b
 assert [len(q)for q in s.splitlines()[::2]]==[8,34,19,20,11,3,31,26,29,8,22,12]
 assert not re.search('[*□�]|待续|未完|唱|歌',s)
 assert '解衣宽带'in s.splitlines()[8] and '战战小虫'in s.splitlines()[20]
 same(list(moments(b)),parts)
 anchor,=[q for q in prior if q['发文号']=='6164598']
 assert anchor['原HTML_SHA256']==RH and anchor['署名']==AUTHOR and anchor['来源']==TARGET
 expected=[z for z in matches if z['对照编号'] in OPEN or (v and z['对照编号']in PRIV)or(o and z['对照编号'].startswith('旧页'))]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==23 and max(int(z['最长连续相同字数'])for z in matches)==4
 if t:
  n=md(t,TID);assert packed(n[530:553:2])==b
  assert [i for i,z in enumerate(n)if TITLE in z]==[530] and n[528].startswith(AUTHOR+' 于 ')
  if r:
   g=archive(r,TID);same(list(frames(g,n,b)),prior)
   if full:byauthor(r,b)
 if mirrorpath:mirror(mirrorpath,b)
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/353'/K
  h=(folder/'6164598.html').read_bytes()
  assert sha(h)==RH and packed(extract(h))==b==(folder/'00 存本.txt').read_bytes()
  assert b'<blockquote' not in h and b'<img ' not in h
  rec=v/'records/audio'
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   records=(rec/f).read_text()
   assert not any(z in records for z in [TITLE,AUTHOR,'执澳宋权柄者','印信者，铸之','6164598']),f
  if full:
   hits,stats=project(b,v,K)
   assert not hits and sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'原题与十一段223字核合，对照',len(expected),'组','私存原件已核'if v else'','北朝发文已核'if r else'','镜像已核'if mirrorpath else'','总集3523件已核'if full else'')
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
