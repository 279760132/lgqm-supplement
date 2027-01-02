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
K='S0968'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def run(p,v,n,m,raw,c,make=False):
 def table(name,h,data):
  f=c/('motion-'+name+'-450.csv')
  if make:
   with f.open('w',encoding='utf-8-sig')as out:
    w=csv.writer(out,lineterminator='\n');w.writerow(h.split());w.writerows(data)
  same(data,read(f))
 def lines(repo,ref,path):return ['']+subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines(True)
 a=lines(n,REV,'content/beichao/712787.md');y=lines(m,M,'content/9025/712787.md')
 assert ''.join(a[1:59])==(raw/'03 原帖.md').read_text()
 assert a[10]==y[10]and 'haowall' in a[10]and '23:19 编辑' in a[12]and '23:19 编辑'in y[12]
 assert len([l for l in a if l.startswith('haowall 于 ')])==1
 x=json.loads((raw/'发文.json').read_bytes())
 assert (x['pid'],x['uid'])==(10378283,108133)
 whole=extract(x['content'].encode());z=whole[:11];b=packed(z)
 assert whole==[a[i].strip().replace(chr(92)+'*','*') for i in range(14,59,2)]
 assert packed([a[i].strip()for i in range(36,59,2)])==(raw/'04 议论.txt').read_bytes()
 for j in range(14,35,2):assert ''.join(a[j].split())==''.join(y[j].split())
 assert b==(raw/'00 存本.txt').read_bytes() and sha(b)=='402d3641d05d86bff79f369947a056cfcc6bb66b4e2c60cb35056a3359175bad'
 assert len(z)==len(set(z))==11 and '17XX年' in z[1]and 'K字提案我同意'in z[5] and '旧金山'in z[9]and len(norm(b.decode()))==926 and count(b)==1036
 assert not any(t in b.decode() for t in ('*','�','<br','发表于','登录'))
 table('lines','编号 固定发文 选本行 北朝行 另存页行 段落 字符 段SHA256 来源',[[K,10378283,2*i+1,14+i*2,14+i*2,('引言'if i==0 else '病房'if i<5 else '表决及后果'if i<9 else '离岸和回望'),count(u.encode()),sha(u.encode()),url(712787,14+i*2,14+i*2)]for i,u in enumerate(z)])
 comparisons=[]
 for k,base,why in [('S0760','035','同署'),('2387',None,'同人物已制')]:
  loc=v/'cloud'/base/k/'02 整理正文.txt' if base else p/'sources/cloud/text'/k/'manuscript.txt'
  q=loc.read_bytes();r=next(e for e in read(p/'sources/cloud/catalog.csv')if e['编号']==k)
  assert r['存本SHA256']==sha(q)
  a1,a2,length=longest(norm(b.decode()),norm(q.decode()))
  assert length<15
  comparisons.append([K,k,r['作品'],why,sha(q),length,a1,a2])
 table('compare','编号 对照号 对照篇名 关系 对照SHA256 归一最长 连续起点 对照起点',comparisons)
 if not make:
  assert (c/'text'/K/'manuscript.txt').read_bytes()==(c/'text'/K/'chapters/001.txt').read_bytes()==b
 print('450 原发与两版存页、11段、议论边界及两稿核合')
if __name__=='__main__':
 p,v,n,m=map(Path,sys.argv[1:]);run(p,v,n,m,v/'cloud/450'/K,p/'sources/cloud')
