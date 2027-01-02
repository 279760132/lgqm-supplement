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
K='S0967'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def run(p,v,n,m,raw,c,make=False):
 def table(name,h,data):
  f=c/('fiction-'+name+'-446.csv')
  if make:
   with f.open('w',encoding='utf-8-sig')as out:
    w=csv.writer(out,lineterminator='\n');w.writerow(h.split());w.writerows(data)
  same(data,read(f))
 def lines(repo,ref,path):return ['']+subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines(True)
 a=lines(n,REV,'content/beichao/539760.md');y=lines(m,M,'content/9025/539760.md')
 assert ''.join(a[1:47])==(raw/'03 原帖.md').read_text()
 assert a[10]==y[10]and '笑看风云淡' in a[10]and '09:10 编辑' in a[12]and '09:10 编辑'in y[12]
 assert len([l for l in a if '发表了：'in l])==11 and len([l for l in a if l.startswith('笑看风云淡 于 ')])==1
 x=json.loads((raw/'发文.json').read_bytes())
 assert (x['pid'],x['uid'])==(5424158,17745)
 z=extract(x['content'].encode());b=packed(z)
 assert z==[a[i].strip()for i in range(14,47,2)]
 for j in range(14,47,2):assert ''.join(a[j].split())==''.join(y[j].split())
 assert b==(raw/'00 存本.txt').read_bytes() and sha(b)=='77fca9d3b420ef0444311be1dad5bcfddd53ebe337058eebe1e6f76549496d4b'
 assert len(z)==len(set(z))==17 and '16XX年' in z[12]and '元老院不得不出面仲裁'in z[-1] and len(norm(b.decode()))==1104 and count(b)==1253
 table('lines','编号 固定发文 选本行 北朝行 另存页行 段落 字符 段SHA256 来源',[[K,5424158,2*i+1,14+i*2,14+i*2,('引言'if i==0 else '背景和立场'if i<4 else '戏说分歧'if i<14 else '传播与仲裁'),count(u.encode()),sha(u.encode()),url(539760,14+i*2,14+i*2)]for i,u in enumerate(z)])
 comparisons=[]
 for k,base,why in [('2228',None,'同署'),('2488',None,'同署')]:
  loc=v/'cloud'/base/k/'02 整理正文.txt' if base else p/'sources/cloud/text'/k/'manuscript.txt'
  q=loc.read_bytes();r=next(e for e in read(p/'sources/cloud/catalog.csv')if e['编号']==k)
  assert r['存本SHA256']==sha(q)
  a1,a2,length=longest(norm(b.decode()),norm(q.decode()))
  assert length<15
  comparisons.append([K,k,r['作品'],why,sha(q),length,a1,a2])
 table('compare','编号 对照号 对照篇名 关系 对照SHA256 归一最长 连续起点 对照起点',comparisons)
 if not make:
  assert (c/'text'/K/'manuscript.txt').read_bytes()==(c/'text'/K/'chapters/001.txt').read_bytes()==b
 print('446 原发与两版存页、17段及同署两稿核合')
if __name__=='__main__':
 p,v,n,m=map(Path,sys.argv[1:]);run(p,v,n,m,v/'cloud/446'/K,p/'sources/cloud')
