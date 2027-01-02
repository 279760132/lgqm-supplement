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
K='S0973'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def run(p,v,n,m,raw,c,make=False):
 def table(name,h,data):
  f=c/('telegram-'+name+'-488.csv')
  if make:
   with f.open('w',encoding='utf-8-sig')as out:
    w=csv.writer(out,lineterminator='\n');w.writerow(h.split());w.writerows(data)
  same(data,read(f))
 def lines(repo,ref,path):return ['']+subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines(True)
 a=lines(n,REV,'content/beichao/484612.md');y=lines(m,M,'content/9025/484612.md')
 author='mariner';title='一封电报（回帖拟题）'
 def save(f,b):
  if make:f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
  else:assert f.read_bytes()==b,f
 save(raw/'03 原帖.md',''.join(a[56:221]).encode())
 if make:
  t=json.loads((c/'484612').read_bytes())
  rec=[dict(j=i,**x)for i,x in enumerate(t['posts']) if x['uid']==7512 or 'pid=4809457'in x['content']]
  save(raw/'发文.json',(json.dumps(rec,ensure_ascii=False,indent=1)+'\n').encode())
  save(raw/'同署发文.json',(c/'authorposts.json').read_bytes())
 posts=json.loads((raw/'发文.json').read_bytes())
 authorposts=json.loads((raw/'同署发文.json').read_bytes())
 assert len(authorposts)==190 and len({r['tid'] for r in authorposts})==123 and all(r['uid']==7512 for r in authorposts)
 related=[r for r in authorposts if re.search('紫明楼|穿云箭|赎城费|拆你的广州城',''.join(extract(r['content'].encode())))]
 assert {r['pid']for r in related}=={5181714,6834179,4809457,4813565}
 table('links','编号 主题号 发文号 时间 类型 内容SHA256',[[K,r['tid'],r['pid'],r['post_time'],{5181714:'另帖大纲',6834179:'另帖游程',4809457:'选本',4813565:'改句'}[r['pid']],sha(r['content'].encode())]for r in related])
 pid=4809457;x=next(r for r in posts if r['pid']==pid)
 assert x['uid']==7512 and x['j']==6
 assert [r['pid']for r in posts if 'pid=4809457' in r['content']]==[4810129,4812612,4812810,4813491]
 assert [r['pid']for r in posts if r['uid']==7512]==[r['pid']for r in authorposts if r['tid']==484612]
 marks=[i for i,l in enumerate(a)if l.rstrip().endswith(' 发表了：')]+[len(a)]
 assert len(marks)==29 and marks[6]==56 and author in a[56] and author in y[54]
 u=extract(x['content'].encode())
 assert u==[a[i].strip()for i in (58,60,62)]==[y[i].strip()for i in (56,58,60)]
 b=packed(u);s=b.decode()
 assert b==''.join(a[58:63]).encode() and count(b)==109 and len(norm(s))==99
 assert sha(b)=='dd619f226d435797d8800aab72f926857e3b443718d0b339d84702ec1a9aa6af'
 assert s.count('“')==s.count('”')==2 and not re.search('[*＊□�■]',s)
 save(raw/'00 存本.txt',b)
 other=extract(next(z for z in posts if z['pid']==4813565)['content'].encode())
 assert other==[a[218].strip()]==[y[194].strip()]
 save(raw/'改句另存.txt',packed(other))
 table('lines','编号 发文号 选本行 北朝行 另存页行 处理 字符 原段SHA256 另版段SHA256 来源',[[K,pid,1+2*i,58+i*2,56+i*2,['设想','老熊','小郭'][i],count(z.encode()),sha(z.encode()),sha(y[56+i*2].strip().encode()),url(484612,58+i*2,58+i*2)]for i,z in enumerate(u)])
 table('posts','编号 发文号 时间 账号 起行 末行 内容SHA256 处理 定位',[[K,r['pid'],r['post_time'],r['uid'],marks[r['j']],marks[r['j']+1]-1,sha(r['content'].encode()),'选本'if r['pid']==pid else '改句另存'if r['pid']==4813565 else '用典说明' if r['pid']==4813482 else '同署讨论' if r['uid']==7512 else '回应原帖',url(484612,marks[r['j']],marks[r['j']+1]-1)]for r in posts])
 comps=[]
 for k in ['2891','N0038','N0042','N0053','N0076','S0832','S0832-02','S0970','2721']:
  q=(p/'sources/cloud/text'/k/'manuscript.txt').read_bytes()
  r=next(r for r in read(p/'sources/cloud/catalog.csv')if r['编号']==k)
  assert (author in r['署名'] or k=='2721') and r['存本SHA256']==sha(q)
  i,j,h=longest(norm(s),norm(q.decode()))
  assert h<15
  comps.append([K,k,r['作品'],sha(q),h,i,j])
 table('compare','编号 对照号 对照作品 对照SHA256 归一最长 连续起点 对照起点',comps)
 if make:
  f=c/K
  save(f/'02 整理正文.txt',b);save(f/'分章/001.txt',b)
  link=url(484612,56,62)
  for name,header,row in [('目录','编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源',[K,1,title,1,5,109,sha(b),link]),('来源与校记','编号 作品 署名 基线 分类 云端存档 选用范围 非空白字符 存本SHA256 制作核查 来源 复核说明',[K,title,author,'北朝回帖新收488','A','公开选本及分章，原档私存','发文4809457全三段，改句4813565另存',109,sha(b),'同署及合署八篇、紫明楼旧事均另作，未见项目同稿成品',link,''])]:
   with (f/(name+'.csv')).open('w',encoding='utf-8-sig')as stream:
    w=csv.writer(stream,lineterminator='\n');w.writerow(header.split());w.writerow(row)
 else:
  assert (c/'text'/K/'manuscript.txt').read_bytes()==(c/'text'/K/'chapters/001.txt').read_bytes()==b
 print('488 核对北朝两种排本、七条同署发文、四条回应及九篇对照，正文109字')
if __name__=='__main__':
 p,v,n,m=map(Path,sys.argv[1:5]);make='--make'in sys.argv
 run(p,v,n,m,(Path('take488/raw')if make else v/'cloud/488')/K,Path('take488')if make else p/'sources/cloud',make)
