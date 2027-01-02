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
def url(t,i,j):return f'https://github.com/lzjluzijie/beichao/blob/{REV}/content/beichao/{t}.md#L{i}-L{j}'
def extract(b):
 h=re.sub(r'(?is)<blockquote\b.*?</blockquote>|<i class="pstatus".*?</i>','',b.decode())
 return [x.strip()for x in html.unescape(re.sub(r'<[^>]*>','',h)).splitlines()if x.strip()]
def packed(x):return ('\n\n'.join(x)+'\n').encode()
if not __debug__:raise SystemExit('需开启断言')
import sys
K='S0971'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def run(p,v,n,m,raw,c,make=False):
 def table(name,h,data):
  f=c/('sendoff-'+name+'-465.csv')
  if make:
   with f.open('w',encoding='utf-8-sig')as out:
    w=csv.writer(out,lineterminator='\n');w.writerow(h.split());w.writerows(data)
  same(data,read(f))
 def lines(repo,ref,path):return ['']+subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines(True)
 a=lines(n,REV,'content/beichao/460121.md');y=lines(m,M,'content/9025/460121.md')
 assert ''.join(a[150:])==(raw/'03 原帖.md').read_text()
 assert a[158]==y[150] and '浪不静' in a[158] and '2013-10-5 21:24:20'in a[158]
 posts=json.loads((raw/'发文.json').read_bytes())
 assert [x['pid']for x in posts]==[4509326,4509605,4510161]
 x=posts[1];assert x['uid']==21679 and 'pid=4509326' in x['content'] and 'pid=4509605'in posts[-1]['content']
 u=extract(x['content'].encode())
 assert u==[a[i].strip()for i in (168,170)] and u[0]==y[158].strip()=='内战记好啊！'
 assert u[1]==y[160].strip().replace(' 300 ','300') and u[1].count('“')==u[1].count('”')==2
 b=packed(u[1:])
 assert b==(raw/'00 存本.txt').read_bytes() and sha(b)=='c9bc83d89c39f957913142aa706a3623d6c969a4dc3aed35fd2eafc8c1ebdaad'
 assert count(b)==193 and len(norm(b.decode()))==159 and u[1].endswith('叩首'+'.'*14)
 assert not any(t in b.decode()for t in ('*','�','<br','发表于','登录','下载附件'))
 table('lines','编号 固定发文 选本行 北朝行 另存页行 段落 字符 段SHA256 来源',[[K,4509605,i,168+i*2,158+i*2,['回应题议，另存','正文，临行至叩首'][i],count(vv.encode()),sha(vv.encode()),url(460121,168+i*2,168+i*2)]for i,vv in enumerate(u)])
 table('posts','编号 固定发文 发文时间 北朝行 内容SHA256 处理 来源',[[K,r['pid'],r['post_time'],j,sha(r['content'].encode()),why,url(460121,j,last)]for r,j,last,why in zip(posts,[150,158,174],[154,170,184],['他人提议','作者回应及独立叙事','他人节引及回应'])])
 comparisons=[]
 for k,base,why in [('2493',None,'同署另作'),('S0765',None,'同署另作'),('N0016',None,'同署已制回帖'),('N0017',None,'同署已制回帖'),('2882',None,'含近署浪不静c另题'),('2613','017','王七索回帖所在主题原作')]:
  loc=v/'cloud'/base/k/'02 整理正文.txt' if base else p/'sources/cloud/text'/k/'manuscript.txt'
  q=loc.read_bytes();r=next(e for e in read(p/'sources/cloud/catalog.csv')if e['编号']==k)
  assert r['存本SHA256']==sha(q)
  a1,a2,length=longest(norm(b.decode()),norm(q.decode()))
  assert length<15
  comparisons.append([K,k,r['作品'],why,sha(q),length,a1,a2])
 table('compare','编号 对照号 对照篇名 关系 对照SHA256 归一最长 连续起点 对照起点',comparisons)
 if not make:
  assert (c/'text'/K/'manuscript.txt').read_bytes()==(c/'text'/K/'chapters/001.txt').read_bytes()==b
 print('465 原发与两版存页、临行全段、三条原发与六份相关稿核合')
if __name__=='__main__':
 p,v,n,m=map(Path,sys.argv[1:]);run(p,v,n,m,v/'cloud/465'/K,p/'sources/cloud')
