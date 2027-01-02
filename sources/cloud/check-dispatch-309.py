from pathlib import Path
import html,json,gzip,csv,hashlib,subprocess,re,unicodedata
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
layout={
'S0933':('肥仔曙','英国人和澳宋人（回帖拟题）','74770',[(1648476,668,670,676,'英国人和澳宋人')]),
'S0934':('风吹戈壁现草泥','商人请客（回帖拟题）','74770',[(6067688,1284,1292,1292,'商人请客')]),
'S0935':('项天鹰','谁去倒格瓦斯（回帖拟题）','74770',[(11284521,1320,1322,1322,'谁去倒格瓦斯')])}
def url(t,i,j):return f'https://github.com/lzjluzijie/beichao/blob/{REV}/content/beichao/{t}.md#L{i}-L{j}'
def extract(b):
 h=re.sub(r'(?is)<blockquote\b.*?</blockquote>|<i class="pstatus".*?</i>','',b.decode())
 return [x.strip()for x in html.unescape(re.sub(r'<[^>]*>','',h)).splitlines()if x.strip()]
def packed(x):return ('\n\n'.join(x)+'\n').encode()
def compare(v,c,b,K):
 s=norm(b.decode())
 for row in read(c/'ready.csv'):
  k=row['编号']
  if k not in ['2854','S0785','S0890','S0894','S0783','2741','N0027','N0029','S0778']:continue
  x=(c/'text'/k/'manuscript.txt').read_bytes()
  assert sha(x)==row['存本SHA256']
  y=norm(x.decode());i,j,m=longest(s,y)
  yield [K,k,row['作品'],row['署名'],sha(x),len(y),i,j,m,sha(s[i:i+m].encode())]
def check(v,p):
 c=p/'sources/cloud'
 posts=read(c/'dispatch-posts-309.csv')
 assert len(posts)==3
 target={r['编号']:r for r in read(c/'editions-309.csv')}
 checks=[]
 data=None
 if len(sys.argv)>4:
  lines=subprocess.check_output(['git','-C',sys.argv[3],'show',REV+':content/beichao/74770.md']).decode().splitlines()
  for line in gzip.open(sys.argv[4]):
   if b'11284521' in line:
    t=json.loads(line)
    if str(t['tid'])=='74770':
     data=t['posts'];break
  assert data
 for k,(author,title,t,parts)in layout.items():
  d=c/'text'/k
  body=(d/'manuscript.txt').read_bytes()
  assert body==(d/'chapters/001.txt').read_bytes() and sha(body)==target[k]['整理SHA256']
  r,=[z for z in posts if z['编号']==k]
  (pid,a,i,j,label),=parts
  assert author==r['署名'] and t==r['主题'] and str(pid)==r['发文号']
  assert [a,i,j]==[int(r[x]) for x in ('署名行','首行','末行')]
  assert url(t,a,j)==r['来源'] and sha(body)==r['文本SHA256']
  checks.extend(compare(v,c,body,k))
  if str(v)=='-':continue
  raw=v/'cloud/309'/k
  h=(raw/(str(pid)+'.html')).read_bytes()
  assert sha(h)==r['原HTML_SHA256']
  assert body==packed(extract(h))==(raw/'00 存本.txt').read_bytes()
  if data:
   post=data[int(r['存档楼序'])-1]
   assert post['pid']==pid and str(post['uid'])==r['账号'] and post['post_time']==r['发文时间'] and post['content'].encode()==h
   assert lines[a-1].startswith(author+' 于 '+post['post_time'])
   assert extract(h)==[x.strip()for x in lines[i-1:j]if x.strip()]
   if k=='S0933':
    q=data[13];assert q['pid']==1649229 and q['uid']!=post['uid']
    b=re.search(r'(?is)<blockquote\b.*?</blockquote>',q['content']).group()
    plain=norm(html.unescape(re.sub(r'<[^>]*>','',b)))
    assert norm(body.decode())[:43]in plain and norm(body.decode())[:44]not in plain
  if '--all'in sys.argv:
   hit,stats=project(body,v,k)
   assert not hit and sum(x[1]for x in stats.values())==3523
 same(checks,read(c/'dispatch-project-309.csv'))
 assert len(checks)==27 and max(x[8]for x in checks)==5
 print('74770三则各一件，27组项目选本核合')
if __name__=='__main__':
 import sys
 if not __debug__:raise SystemExit('请启用断言')
 check(*map(Path,sys.argv[1:3]))
