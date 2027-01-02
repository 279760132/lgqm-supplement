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
from urllib.parse import unquote
import io,sys
TOWER='https://github.com/Ac-heron/luxun/blob/b859e5043211b9ead7417ba3f5776e81eaf9213c/全集/坟/论雷峰塔的倒掉.md'
EARLY='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def show(p,rev,x):return subprocess.check_output(['git','-C',p,'show',rev+':'+x]).decode().splitlines()
def table(h,rows):
 f=io.StringIO();csv.writer(f,lineterminator='\n').writerows([h.split(','),*rows]);return f.getvalue().encode('utf-8-sig')
def ref(i,l,r):return f'https://github.com/lzjluzijie/beichao/blob/{REV}/content/beichao/{i}.md#L{l}-L{r}'
def extract(h):
 return [s.strip()for s in html.unescape(re.sub('<[^>]+>','',re.sub(r'(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',h))).splitlines()if s.strip()]
def build(body,n,t,o,w,books):
 assert count(body)==768 and len(norm(body.decode()))==678
 assert not re.search('[*＊�□]',body.decode()) and body.decode().count('髨')==4 and body.decode().count('文得四')==3
 lines=body.decode().splitlines();assert len(lines)==21 and len(set(lines[::2]))==11 and lines[0]=='论圣船的倒掉' and lines[-1]=='活该。'
 old=show(o,EARLY,'content/9025/785081.md')
 assert lines==old[563:584]
 x=show(n,REV,'content/beichao/785081.md')
 assert x[635:656]==lines and '丰城轮'in x[3]
 book=books[785081];assert [j for j,r in enumerate(book['posts'],1)if r['uid']==5947]==[54,92]
 posts=[]
 for i,num,what in [(785081,54,'原题和十段正文'),(785081,92,'同署讨论拆船，非续篇'),(690411,34,'读者推荐大穿越时代，非下文出处证明'),(690411,51,'王秋和三地新闻，疑为摘引，待核'),(690411,53,'繁华烬燃推荐谍影重重，旧页入口'),(690411,56,'费用讨论'),(641469,44,'议抚引例，帖内提到姚雪垠'),(641469,45,'设想变换敌方称呼'),(641469,57,'原发人说明作品引用问题')]:
  b=books[i];a=b['posts'][num-1];z=show(n,REV,f'content/beichao/{i}.md')
  bounds=[j for j,v in enumerate(z,1)if '发表了：'in v]+[len(z)+1];l,r=bounds[num-1],bounds[num]-1
  assert len(bounds)==len(b['posts'])+1 and a['post_time'] in z[l-1]
  author=z[l-1].split(' 于 ')[0];h=a['content'];txt=extract(h);s=''.join(txt)
  if (i,num)==(785081,54):assert a['pid']==12674659 and author=='鹰从天降'and txt==lines[::2]
  if (i,num)==(690411,53):assert '谍影重重'in unquote(h)
  if (i,num)==(690411,51):assert a['pid']==10560715 and all(q in s for q in ('王秋','运盛一号','中远星'))
  if (i,num)==(641469,44):assert a['pid']==8277945 and '姚雪垠'in s
  posts.append([i,num,a['pid'],author,a['post_time'],len(norm(s)),sha(h.encode()),what,ref(i,l,r)])
 data=t.read_bytes()
 assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='15fd2a3226d2d2cc7e09510783a69abab9ae2708'
 obj=data.decode().splitlines();assert '鲁迅'in obj[3]
 ranges=[(6,9),(11,20),(22,25),(27,27),(29,31),(33,34),(37,41),(43,47),(49,51),(52,52)]
 pairs=[]
 for j,(i,e)in enumerate(ranges,1):
  a=lines[j*2];b=''.join(obj[i-1:e]);u,v,m=longest(norm(a),norm(b))
  pairs.append([j,j*2+1,636+2*j,564+2*j,len(a),sha(a.encode()),i,e,m,sha(norm(a)[u:u+m].encode()),ref(785081,636+2*j,636+2*j),TOWER+f'#L{i}-L{e}'])
 q=show(w,WIKI,'data/wikitext/谍影重重.txt')
 assert q[1973]=='==二十八=='and q[2011]=='==二十九==' and q[2049]=='==三十=='
 assert q[1974:2011]==q[2012:2049] and len([v for v in q[1974:2011]if v.strip()])==17
 return {'ship-posts-339.csv':table('主题,存档序,固定发文,账号,时间,去引文归一字数,原HTML_SHA256,用途,来源',posts),
 'ship-parallel-339.csv':table('段序,选本行,北朝行,早期备份行,字数,原段SHA256,鲁迅参照起行,参照止行,归一最长连续字数,命中段归一SHA256,原帖,参照',pairs)}
def source(f):
 x={}
 for line in gzip.open(f):
  if not any(q in line for q in (b'"tid": 641469,',b'"tid": 690411,',b'"tid": 785081,')):continue
  r=json.loads(line)
  if r['tid']in [641469,690411,785081]:x[r['tid']]=r
  if len(x)==3:break
 return x
if __name__=='__main__':
 if not __debug__:raise SystemExit('须启用断言')
 p,v,n,o,w,f,t,archive=map(Path,sys.argv[1:])
 c=p/'sources/cloud';d=c/'text/S0948'
 b=(d/'manuscript.txt').read_bytes();books=source(f)
 assert b==(d/'chapters/001.txt').read_bytes()==(v/'cloud/339/S0948/00 存本.txt').read_bytes()
 assert (v/'cloud/339/S0948/12674659.html').read_text()==books[785081]['posts'][53]['content']
 for fn,raw in build(b,n,t,o,w,books).items():assert raw==(c/fn).read_bytes()
 assert sha(archive.read_bytes())=='fb350aa2dfef8688dd93dac79410bc6b2252503dd6e9d20a902601ec5b914bc6'
 rows=archive.read_text().splitlines()
 assert rows[1355:1374]==rows[1375:1394] and rows[1372]=='</p><p><br/>'
 data=[html.unescape(re.sub('<[^>]+>','',x)).strip()for x in rows[1355:1373]]
 q=show(w,WIKI,'data/wikitext/谍影重重.txt')
 assert data==[x.strip()for x in q[1974:2011]if x.strip()]+['']
 hits,stats=project(b,v,'S0948');assert not hits and sum(s[1]for s in stats.values())==3523
 print('339 原帖两份存档、十段改写对照、三串九帖、旧页缺章和3523件底稿核合')
