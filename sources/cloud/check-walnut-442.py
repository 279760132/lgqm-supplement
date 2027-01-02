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
K='S0966'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def run(p,v,n,m,raw,c,make=False):
 def table(name,h,data):
  f=c/('walnut-'+name+'-442.csv')
  if make:
   with f.open('w',encoding='utf-8-sig')as out:
    w=csv.writer(out,lineterminator='\n');w.writerow(h.split());w.writerows(data)
  same(data,read(f))
 def lines(repo,ref,path):return ['']+subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines(True)
 a=lines(n,REV,'content/beichao/531428.md');y=lines(m,M,'content/9025/531428.md')
 assert ''.join(a[182:237])==(raw/'03 原帖.md').read_text()
 assert a[182]==y[180]and '东莞义士' in a[182]and '11:43 编辑' in a[184]and '11:43 编辑'in y[182]
 x=json.loads((raw/'发文.json').read_bytes())
 assert (x['pid'],x['uid'])==(5209253,13051)and 'pid=5209066' in x['content']
 z=extract(x['content'].encode());b=packed(z)
 assert z==[a[i].strip()for i in range(196,237,2)]==[y[i].strip()for i in range(190,231,2)]
 assert b==(raw/'00 存本.txt').read_bytes() and sha(b)=='cd798fe7e85a58e7864280b83991909d9f9befa50473b98051c6882e9d761954'
 assert len(z)==len(set(z))==21 and all(t.startswith('甲：' if i%2 else '乙：')for i,t in enumerate(z[1:],1))
 assert '节选如下' in z[0] and '江米条' in z[-2] and len(norm(b.decode()))==382 and count(b)==469
 assert all('东莞义士' in a[i]for i in (280,352))and '拉澳片'in a[290] and '拉洋片'in a[360]
 table('lines','编号 固定发文 选本行 北朝行 另存页行 角色 字符 段SHA256 来源',[[K,5209253,2*i+1,196+i*2,190+i*2,u[0] if i else '背景',count(u.encode()),sha(u.encode()),url(531428,196+i*2,196+i*2)]for i,u in enumerate(z)])
 comparisons=[]
 for k,base,why in [('2299',None,'同帖主文'),('2292','093','同署'),('2207-03','106','异署，另有同名账号发片段'),('S0856','099','同名转帖账号')]:
  loc=v/'cloud'/base/k/'02 整理正文.txt' if base else p/'sources/cloud/text'/k/'manuscript.txt'
  q=loc.read_bytes();r=next(e for e in read(p/'sources/cloud/catalog.csv')if e['编号']==k)
  assert r['存本SHA256']==sha(q)
  a1,a2,length=longest(norm(b.decode()),norm(q.decode()))
  assert length<15
  comparisons.append([K,k,r['作品'],why,sha(q),length,a1,a2])
 table('compare','编号 对照号 对照篇名 关系 对照SHA256 归一最长 连续起点 对照起点',comparisons)
 if not make:
  assert (c/'text'/K/'manuscript.txt').read_bytes()==(c/'text'/K/'chapters/001.txt').read_bytes()==b
 print('442 核桃酥原帖与两版存页、21段、10轮对话、4件关联稿核合')
if __name__=='__main__':
 p,v,n,m=map(Path,sys.argv[1:]);run(p,v,n,m,v/'cloud/442'/K,p/'sources/cloud')
