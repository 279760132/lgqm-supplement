from pathlib import Path
import html,json,gzip,csv,hashlib,subprocess,re,unicodedata
K=CHILD="S0930"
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
layout={
'S0930':('xuelindiao','勋素济的两则通电（回帖拟题）','600017',[(7169962,450,454,456,'两则通电')]),
'S0931':('gdragonflyj','广府抗疫祭文（编拟题）','696581',[(9884322,132,134,152,'祭文')]),
'S0932':('以一敌七','红菊行动及猎杀曹芭蕉构想（编拟题）','644417',[(8369236,26,28,30,'行动简介'),(8370306,46,54,54,'剧情构思'),(8370786,84,98,108,'影片设想及后续'),(8371125,124,132,132,'追答')])}
def url(t,i,j):return f'https://github.com/lzjluzijie/beichao/blob/{REV}/content/beichao/{t}.md#L{i}-L{j}'
def extract(b):
 h=re.sub(r'(?is)<blockquote\b.*?</blockquote>|<i class="pstatus".*?</i>','',b.decode())
 return [x.strip()for x in html.unescape(re.sub(r'<[^>]*>','',h)).splitlines()if x.strip()]
def packed(x):return ('\n\n'.join(x)+'\n').encode()
def compare(v,c,b):
 s=norm(b.decode())
 for row in read(c/'ready.csv'):
  k=row['编号']
  if k not in ['2481','2622-02','S0727-01']:continue
  x=(c/'text'/k/'manuscript.txt').read_bytes()
  assert sha(x)==row['存本SHA256']
  y=norm(x.decode());i,j,m=longest(s,y)
  yield [K,k,row['作品'],row['署名'],sha(x),len(y),i,j,m,sha(s[i:i+m].encode())]
def check():
 import sys
 if not __debug__: raise RuntimeError('需启用断言')
 v,p=map(Path,sys.argv[1:3]);c=p/'sources/cloud'
 body=(c/'text/S0930/manuscript.txt').read_bytes()
 assert body==(c/'text/S0930/chapters/001.txt').read_bytes()and sha(body)=='5875885a27f990c80ac891a6c809aabcb43fcf0cbc34d91e9248ce9a98d498e3'
 same(list(compare(v,c,body)),read(c/'dispatch-project-302.csv'))
 posts=read(c/'dispatch-posts-302.csv')
 assert len(posts)==8 and len({x['发文号']for x in posts})==8
 if str(v)!='-':
  raw=v/'cloud/302'
  archive={}
  if len(sys.argv)>4:
   with gzip.open(sys.argv[4])as data:
    for line in data:
     if not any(x in line for x in (b'7169962',b'9884322',b'8369236')):continue
     z=json.loads(line);t=str(z['tid'])
     if t in ['600017','696581','644417']:archive[t]=z['posts']
     if len(archive)==3:break
  for k,(author,title,t,parts)in layout.items():
   if archive:
    a=subprocess.check_output(['git','-C',sys.argv[3],'show',REV+':content/beichao/'+t+'.md']).decode().splitlines()
   pieces=[]
   for r in posts:
    if r['编号']!=k:continue
    pid=r['发文号'];fn=raw/k/(pid+'.html')
    if archive:
     x=archive[t][int(r['存档楼序'])-1]
     assert [str(x['pid']),str(x['uid']),x['post_time']]==[pid,r['账号'],r['发文时间']]
     b=x['content'].encode()
     assert a[int(r['署名行'])-1].startswith(author+' 于 '+x['post_time'])
     assert extract(b)==[z.strip()for z in a[int(r['首行'])-1:int(r['末行'])]if z.strip()]
     assert sha(b)==r['原HTML_SHA256']
    if int(pid)not in [x[0]for x in parts]:continue
    h=fn.read_bytes();assert sha(h)==r['原HTML_SHA256']
    z=packed(extract(h));assert sha(z)==r['文本SHA256']
    pieces.append(z)
   b=b'\n'.join(pieces)
   assert b==(raw/k/'00 存本.txt').read_bytes()
   assert b==(body if k==K else (raw/k/'02 整理正文.txt').read_bytes())
   assert b==b''.join(x.read_bytes()for x in sorted(((c/'text'/k/'chapters')if k==K else (raw/k/'分章')).glob('*.txt')))
   assert sha(b)==next(r['整理SHA256']for r in read(c/'editions-302.csv')if r['编号']==k)
  if '--all'in sys.argv:
   hit,stats=project(body,v)
   assert not hit and sum(t[1]for t in stats.values())==3523
 print('S0930两则通电及三篇对照核合', '原件三组复核'if str(v)!='-'else'')
if __name__=='__main__':check()
