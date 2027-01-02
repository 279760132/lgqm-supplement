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
K='S0970'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def run(p,v,n,m,raw,c,make=False):
 def table(name,h,data):
  f=c/('parcel-'+name+'-458.csv')
  if make:
   with f.open('w',encoding='utf-8-sig')as out:
    w=csv.writer(out,lineterminator='\n');w.writerow(h.split());w.writerows(data)
  same(data,read(f))
 def lines(repo,ref,path):return ['']+subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines(True)
 a=lines(n,REV,'content/beichao/759369.md');y=lines(m,M,'content/9025/759369.md')
 assert ''.join(a[1:49])==(raw/'03 原帖.md').read_text()
 assert a[10]==y[10] and 'mariner' in a[10] and '2018-6-23 20:03:07' in a[10] and '我的临高启明去哪儿了'in a[4]
 x,=json.loads((raw/'发文.json').read_bytes())
 assert (x['pid'],x['uid'])==(11884034,7512)
 u=extract(x['content'].encode());assert len(u)==19 and u[7].endswith(':funk:')
 z=[u[0],u[5],u[6],u[7][:-6],*u[12:15]];b=packed(z)
 pos=[12,24,26,28,40,40,40];alt=[12,18,20,22,28,28,28]
 def clean(x):return x.split('![]')[0].strip().removesuffix(':funk:')
 for i,vv in enumerate(z[:4]+[''.join(z[4:])]):
  assert vv==clean(a[pos[i]]) and ''.join(vv.split())==''.join(clean(y[alt[i]]).split())
 assert b==(raw/'00 存本.txt').read_bytes() and sha(b)=='a5ebc5be14e91844984d922963bd0bdd709e619920c1b8cb0cf7e9f957d67703'
 assert '酉戊时'in z[2] and '喝到'in z[2] and '谢瑞林'in z[4] and len(norm(b.decode()))==247 and count(b)==288
 assert not any(t in b.decode() for t in ('*','�','<br','发表于','登录',':funk:','下载附件'))
 table('lines','编号 固定发文 选本行 北朝行 另存页行 段落 字符 段SHA256 来源',[[K,11884034,2*i+1,j,alt[i],['签收疑问','换景','收件','开匣','人物','对话起','对话止'][i],count(vv.encode()),sha(vv.encode()),url(759369,j,j)]for i,(j,vv) in enumerate(zip(pos,z))])
 imgs=[]
 for i,j in enumerate((12,28,40)):
  name=a[j].split('@main/img/')[1].split(')')[0];assert name in y[{12:12,28:22,40:28}[j]]
  data=subprocess.check_output(['git','-C',n,'show',REV+':img/'+name])
  assert sha(data).startswith(('9f26a14981','09ca1f8827','3dd5a71fcf')[i])
  imgs.append([K,i+1,j,len(data),sha(data),['订单显示已确认收货，来世会通快递。交易信息不转录','锦衣卫翻读《临高启明》，桌上放红匣','一人坐读，一人站立指向桌面，桌上两张流通券，保留题注及问话'][i],url(759369,j,j)])
 table('images','编号 图序 北朝行 字节 原图SHA256 核读 来源',imgs)
 comparisons=[]
 for k,base,why in [(k,None,'同署已制回帖'if k.startswith('N')else'同署另作')for k in ('2891','N0038','N0042','N0053','N0076','S0832-02')]:
  loc=v/'cloud'/base/k/'02 整理正文.txt' if base else p/'sources/cloud/text'/k/'manuscript.txt'
  q=loc.read_bytes();r=next(e for e in read(p/'sources/cloud/catalog.csv')if e['编号']==k)
  assert r['存本SHA256']==sha(q)
  a1,a2,length=longest(norm(b.decode()),norm(q.decode()))
  assert length<15
  comparisons.append([K,k,r['作品'],why,sha(q),length,a1,a2])
 table('compare','编号 对照号 对照篇名 关系 对照SHA256 归一最长 连续起点 对照起点',comparisons)
 if not make:
  assert (c/'text'/K/'manuscript.txt').read_bytes()==(c/'text'/K/'chapters/001.txt').read_bytes()==b
 print('458 原发与两版存页、七段、三图及六份同署稿核合')
if __name__=='__main__':
 p,v,n,m=map(Path,sys.argv[1:]);run(p,v,n,m,v/'cloud/458'/K,p/'sources/cloud')
