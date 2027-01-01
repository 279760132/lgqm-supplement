from pathlib import Path
import html,json,gzip,csv,hashlib,subprocess,re,unicodedata
K=CHILD='S0929';AUTHOR='为了吃饭，前进';NAME='博铺观港（回帖拟题）'
REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def count(v):return len(''.join(v.decode().split()))
def write(p,data):
    with p.open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(data)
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
def project(body,private):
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
URL='https://github.com/lzjluzijie/beichao/blob/'+REV+'/content/beichao/679133.md#L278-L280'
H='4ecfd349cfd01347b03f380a02d680cd6221aa166feec405d51a07745de3263c'
def extract(b):
 assert b.count(b'<img')==1 and b'titter.gif'in b and b'<blockquote'not in b
 t=html.unescape(re.sub('<[^>]+>','',b.decode())).strip()
 assert sha((t+'\n').encode())==H
 return (t+'\n').encode()
def compare(body,p,v):
 s=norm(body.decode())
 def add(k,title,a,b):
  y=norm(b.decode('utf-8-sig'));i,j,h=longest(s,y)
  return [K,k,title,a,sha(b),len(y),i,j,h,sha(s[i:i+h].encode())]
 c=p/'sources/cloud'
 for r in read(c/'ready.csv'):
  k=r['编号']
  if k not in '2393 2422 2392 2926 2379 2070 S0855'.split():continue
  b=(c/'text'/k/'manuscript.txt').read_bytes();assert sha(b)==r['存本SHA256']
  yield add(k,r['作品'],r['署名'],b)
 if not v:return
 lib=v/'library/临高启明同人底稿总集'
 for r in read(lib/'底稿索引.csv'):
  if r['卷号']!='1001':continue
  b=(lib/r['文件']).read_bytes();assert sha(b)==r['SHA256']
  yield add('1001/'+r['原序'],r['篇名'],r['作者'],b)
def check():
 import sys
 if not __debug__:raise SystemExit('请启用断言')
 root=Path(__file__).resolve().parent
 v,p=map(Path,sys.argv[1:3]);v=None if str(v)=='-' else v
 folder=p/'sources/cloud/text'/K
 body=(folder/'manuscript.txt').read_bytes()
 assert sha(body)==H and count(body)==168 and body==(folder/'chapters/001.txt').read_bytes()
 for f in ['catalog','ready','chapters-301']:
  a,=[r for r in read(root/(f+'.csv'))if r['编号']==K]
  assert a['来源']==URL and a.get('SHA256',a.get('存本SHA256'))==H
 ds=read(root/'port-project-301.csv')
 assert len(ds)==162 and max(int(x['最长连续相同字数'])for x in ds[7:])==3
 same(list(compare(body,p,v)),ds if v else ds[:7])
 if v:
  raw=v/'cloud/301'/K
  h=(raw/'9359537.html').read_bytes()
  assert sha(h)=='3011eb94f85f58dff76f83beeb22a981cda0042c78caa096bf180b49a11ab22a'
  assert extract(h)==(raw/'00 存本.txt').read_bytes()==body
  if len(sys.argv)>3:
   source=subprocess.check_output(['git','-C',sys.argv[3],'show',REV+':content/beichao/679133.md']).decode().splitlines()
   assert source[277].startswith(AUTHOR+' 于 2016-12-18 21:42:03') and source[279]+'\n'==body.decode()
   with gzip.open(sys.argv[4])as f:
    d=next(json.loads(l) for l in f if b'9359537'in l and str(json.loads(l)['tid'])=='679133')
   u,=[x for x in d['posts']if str(x['pid'])=='9359537']
   assert u['content'].encode()==h and str(u['uid'])=='11494'and u['post_time']=='2016-12-18 21:42:03'
  if '--all'in sys.argv:
   matches,stats=project(body,v)
   assert not matches and sum(x[1]for x in stats.values())==3523
 print('S0929正文及单件168字核合，复验对照',len(ds)if v else 7)
if __name__=='__main__':check()
