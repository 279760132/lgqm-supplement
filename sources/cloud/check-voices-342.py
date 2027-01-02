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
def md(p,TID=5448):
 return ['']+subprocess.check_output(['git','-C',p,'show',REV+f':content/beichao/{TID}.md']).decode().splitlines()
D={'S0952':(763959,23,12032800,214,222,'默问苍天','黄宗羲访临高','b16796250aeaef6791f9e4289723753598b1c2a36842fb5ac0138ceadfbbd3ab','31d4497035b03ebdef5f693cb84f34a3d493ee84e865236d7d002b5109eed56d',159,131),'S0953':(559554,44,7823401,560,572,'ydw0514','钱朵朵敲响景阳钟','40ec7b7bcc8cbe0c4b9c60cfac40c5bf847fb8be827cfac8b9cdf3ee4fb514c8','c8aec15562962b48cfe16446ed909d2eface578cf079fc91bdc301055b691c62',175,158)}
RAW='4ef5010e8944ab6638b8944b116c307fe5233e2a035abe5b86207c2209a2d9b6'
CORR=[(107,'(','（','原114位为全角右括号，括内交代父子关系，统一宽度'),(162,'"','”','第44位开启直接引语，至此结束，第163位再看转入第三人称反应')]
def convert(b,reverse=False):
 assert sha(b)==(D['S0953'][7]if reverse else RAW)
 x=list(b.decode());assert x[43]=='“'and x[113]=='）'and ''.join(x[162:164])=='再看'
 for j,a,z,q in CORR:
  if reverse:a,z=z,a
  assert x[j-1]==a;x[j-1]=z
 y=''.join(x).encode()
 assert sha(y)==(RAW if reverse else D['S0953'][7])and norm(y.decode())==norm(b.decode())
 return y
def target(k):
 tid,num,pid,first,line,*_=D[k]
 return url(tid,first,line)
def draft(k,h):
 assert sha(h)==D[k][8];x=extract(h)
 assert len(x)==(1 if k=='S0952'else 2)
 if k=='S0953':assert x[1]=='@钱水廷'
 raw=packed(x[:1]);b=raw if k=='S0952'else convert(raw)
 assert sha(b)==D[k][7]
 return raw,b
OPEN='2227 2633 2522 S0322 S0615 2771 F23 2232 S0925 S0783 S0784 S0785 2854 S0894 S0935'.split()
OLD='蓝徽旗下 南山计划（终结篇） 巫盅宣判'.split()
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def refs(k,b,c,v,o):
 t=norm(b.decode());cat={r['编号']:r for r in read(c/'catalog.csv')}
 def one(j,title,author,z):
  s=norm(z.decode('utf-8-sig'));a,d,m=longest(t,s)
  return [k,j,title,author,sha(z),len(s),a,d,m,sha(t[a:a+m].encode())]
 for j in OPEN+(['2355']if v else[]):
  src=c/'text'/j/'manuscript.txt'if j in OPEN else v/'cloud/085/2355/02 整理正文.txt'
  z=src.read_bytes();r=cat[j]
  assert sha(z)==r['存本SHA256']
  if j in OPEN[:7]:assert r['署名']=='默问苍天'
  if j in ['2232','2355']:assert r['署名']=='ydw0514'
  yield one(j,r['作品'],r['署名'],z)
 if v:
  lib=v/'library/临高启明同人底稿总集'
  r,=[x for x in read(lib/'底稿索引.csv')if x['卷号']=='2003' and x['原序']=='65']
  z=(lib/r['文件']).read_bytes();assert sha(z)==r['SHA256']and '钱朵朵'in r['篇名']
  yield one('2003#65',r['篇名'],r['作者'],z)
 if o:
  for q in OLD:
   z=subprocess.check_output(['git','-C',o,'show',BASE+':data/wikitext/'+q+'.txt'])
   yield one('旧页'+q,q,'旧页对照',z)
FRAMES={'S0952':{17:'同署议论共和与改名时机',18:'他人回复，第23帖引此楼',22:'前楼简评',23:'去前引，222行对答全段',24:'他人议论，非续篇'},'S0953':{43:'同署提及武则天，非正文',44:'去编辑栏及引语，仅取572行；574为提醒',45:'同署另答身份继承',46:'同署说明设定与人物年龄',47:'同署答读者，非续篇'}}
def context(k,g,n,b):
 t,j,pid,first,line,author,title,H,RH,cnt,nn=D[k]
 a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
 assert g['tid']==t and len(g['posts'])==len(a)==g['post_count']+1
 assert all(p['post_time']in n[i] for p,i in zip(g['posts'],a))
 u=g['posts'][j-1]
 assert [i for i,p in enumerate(g['posts'],1)if p['uid']==u['uid']]==([17,23]if k=='S0952'else[43,44,45,46,47])
 assert u['pid']==pid and a[j-1]==first and n[first].startswith(author+' 于 ')
 h=u['content'].encode();orig,z=draft(k,h);assert b==z and orig==packed([n[line]])
 if k=='S0952':
  assert g['posts'][17]['pid']==12031844 and b'pid=12031844&amp;ptid=763959'in h and '改元共和'in n[174]
 else:
  assert b'pid=7822206&amp;ptid=559554'in h and all(x['pid']!=7822206 for x in g['posts'])
  assert '09:46 编辑'in n[562]and '脑洞'in n[600]and '朵朵才50'in n[600]
 for q,note in FRAMES[k].items():
  r=g['posts'][q-1];i=a[q-1];e=a[q]-4
  assert n[e+2].startswith('-----')
  yield [k,t,q,r['pid'],r['post_time'],n[i].split(' 于 ')[0],i,e,sha(r['content'].encode()),note,url(t,i,e)]
def details(k,b):
 raw=b if k=='S0952'else convert(b,True)
 ids=([(1,21,'虚构纪年、来访者及地点'),(22,81,'谈兴亡，省略号原有'),(82,111,'文德嗣作答'),(112,159,'共和与监督，答复结束')]if k=='S0952'else[(1,43,'钟响，主席与到场者'),(44,94,'引语开始，宣布飞艇失事'),(95,125,'包围宣告，107位左括号'),(126,162,'要求授权，162位后双引号'),(163,177,'转述潜水艇的反应，原楼本段至此结束')])
 for start,end,note in ids:
  a=raw.decode()[start-1:end].encode();z=b.decode()[start-1:end].encode()
  yield [k,D[k][2],D[k][4],start,end,count(z),sha(a),sha(z),note,target(k)]
def edits():
 for i,x,y,note in CORR:yield ['S0953',7823401,572,i,x,y,ord(x),ord(y),RAW,D['S0953'][7],note,target('S0953')]
def threads(path):
 need={z[0]for z in D.values()};tags=[str(t).encode()for t in need];res={}
 with gzip.open(path)as f:
  for y in f:
   if not any(q in y for q in tags):continue
   z=json.loads(y)
   if z['tid']in need:res[z['tid']]=z
   if len(res)==2:break
 assert need==res.keys()
 return res
def allfiles(v,books):
 lib=v/'library/临高启明同人底稿总集'
 arc=read(lib/'底稿索引.csv');assert len(arc)==3555
 count=0;terms=set()
 for b in books:
  s=norm(b.decode())
  terms.update(s[i:i+15]for i in range(len(s)-14))
 for r in arc:
  if not r['文件']:continue
  body=(lib/r['文件']).read_bytes();assert sha(body)==r['SHA256']
  count+=1;s=norm(body.decode('utf-8-sig'))
  assert not any(s[i:i+15]in terms for i in range(len(s)-14)),(r['卷号'],r['原序'])
 assert count==3523
def check(v,p,o,d,t,r,full):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('voices-'+key+'-342.csv'),h)
 prior=evidence('posts','b95eee213ff2bc7aca109e369af534f09c483e4a644db9846d9c02fd96784a36')
 parts=evidence('lines','7c3dd53094886538efa9d31b283f19e44e51b1ba22f6ccf3101b880a6bb2a859')
 matches=evidence('project','2b0ab7c23ef1b1f406350a0e408ab2a67cb671f2ce50d88302f954aa471cec43')
 changes=evidence('edits','026255cbad4ac8c0217a2494e16f0d9b60b57debf0c45434662a331a13dc162c')
 same(list(edits()),changes)
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 assert all(prod[k]['已生成音频']=='是'for k in ('F23','2232','2003'))
 gs=threads(r)if r else{}
 books=[]
 for k,(tid,j,pid,first,line,author,title,H,RH,cnt,nn)in D.items():
  def find(f):
   x,=[x for x in read(f)if x['编号']==k];return x
  book=title+'（回帖拟题）'
  if d:
   path=d/k;fs=path/'分章';b=(path/'02 整理正文.txt').read_bytes()
   meta=[find(path/'来源与校记.csv')];idx=find(path/'目录.csv')
  else:
   base=c/'text'/k;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
   meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-342.csv')
   e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==target(k)
   assert prod[k]['版本指纹']==H[:12]and prod[k]['作品']==book
  assert all(z['署名']==author and z['作品']==book and z['存本SHA256']==H and z['来源']==target(k)for z in meta)
  assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
  assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==cnt
  assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',title,'1','1',str(cnt),H,target(k)]
  s=b.decode().strip();assert packed([s])==b and len(norm(s))==nn
  assert all(s.count(a)==s.count(y)for a,y in ('“”','‘’','（）'))
  assert not re.search('[*□�]|待续|未完|唱|歌',s)
  if k=='S0952':
   assert len(s)==159 and s.count('……')==2 and s.count('“')==2
   assert s.startswith('1645年')and s[81:84]=='文德嗣'and s.endswith('人亡政息。”')
   raw=b
  else:
   assert len(s)==177 and '马前卒'in s and '潜水艇'in s and s[153:161]=='bababala'
   raw=convert(b,True);assert convert(raw)==b and len(raw.decode())==len(b.decode())
   assert [i for i,(u,w)in enumerate(zip(raw.decode(),b.decode()),1)if u!=w]==[107,162]
  books.append(b)
  same(list(details(k,b)),[z for z in parts if z['编号']==k])
  work=[z for z in matches if z['编号']==k]
  expected=[z for z in work if z['对照编号']in OPEN or(v and z['对照编号']in ['2355','2003#65'])or(o and z['对照编号'].startswith('旧页'))]
  same(list(refs(k,b,c,v,o)),expected)
  assert len(work)==20 and max(int(z['最长连续相同字数'])for z in work)==(4 if k=='S0952' else 5)
  pp=[z for z in prior if z['编号']==k]
  assert len(pp)==5 and any(q['原HTML_SHA256']==RH and q['发文号']==str(pid)for q in pp)
  if t:
   n=md(t,tid);assert packed([n[line]])==raw and n[first].startswith(author+' 于 ')
   if r:same(list(context(k,gs[tid],n,b)),pp)
  if v:
   root=d/'raw'/k if d else v/'cloud/342'/k
   h=(root/f'{pid}.html').read_bytes()
   assert draft(k,h)==(raw,b)and (root/'00 存本.txt').read_bytes()==raw
  print(k,cnt,'字，选本、段位和历史改动已核，比对',len(expected),'组')
 if v:
  rec=v/'records/audio'
  rec65,=[x for x in read(rec/'底稿对照.csv')if x['卷号']=='2003'and x['原序']=='65']
  assert rec65['SHA256']==next(q['对照SHA256']for q in matches if q['对照编号']=='2003#65')
  for file in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   x=(rec/file).read_text()
   assert not any(term in x for term in ['黄宗羲访临高','黄宗羲访问临高','窑洞对','周期率的支配力','钱朵朵敲响景阳钟','撞响了景阳钟','三叉戟飞艇','元老院终身独裁官','12032800','7823401']),file
  if full:allfiles(v,books)
 print('私存原件已核'if v else'公开复验','两串十楼已核'if r else'','总集3523件已核'if full else'')
if __name__=='__main__':
 import argparse
 if not __debug__:raise SystemExit('须启用断言')
 p=argparse.ArgumentParser(description='私存库 补遗库 [原书库 [暂存批次目录]]，纯公库用 - .')
 for q in ['private','public']:p.add_argument(q,type=Path)
 for q in ['original','stage']:p.add_argument(q,nargs='?',type=Path)
 p.add_argument('--north',type=Path);p.add_argument('--thread',type=Path)
 p.add_argument('--all',action='store_true');a=p.parse_args()
 def path(d):return None if str(d)=='-' else d
 assert not a.all or path(a.private)
 assert not a.thread or a.north
 check(path(a.private),a.public,path(a.original),a.stage,a.north,a.thread,a.all)
