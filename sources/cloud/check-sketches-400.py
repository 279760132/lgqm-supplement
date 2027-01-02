"""核北朝四帖。给出私存库、公库、北朝库和帖子压缩档路径。"""
import csv,io,hashlib,gzip,json,html,re,subprocess,sys,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
v,p,bc,source=map(Path,sys.argv[1:])
d=Path(__file__).parent;make=__name__=='__assemble__'
c=p/'sources/cloud';base=d/'raw' if make else v/'cloud/400'
rev='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def emit(name,fields,table):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(fields.split());w.writerows(table)
 f=d/(name+'-400.csv');z=s.getvalue().encode('utf-8-sig')
 if make:f.write_bytes(z)
 assert f.read_bytes()==z,f
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def parse(s):
 s=re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',s)
 return [t.strip()for t in html.unescape(re.sub('(?s)<[^>]+>','',s)).splitlines()if t.strip()]
def url(t,a,b):return f'https://github.com/lzjluzijie/beichao/blob/{rev}/content/beichao/{t}.md#L{a}-L{b}'
ids={53852,549725,5448};raw={}
for line in gzip.open(source):
 if not any(b in line for b in [b'1122306',b'5701346',b'161899',b'99240']):continue
 g=json.loads(line)
 if int(g['tid'])in ids:raw[int(g['tid'])]=g
assert set(raw)==ids
posts=[];lines=[];reps=[];need=set()
lib=v/'library/临高启明同人底稿总集';audio=v/'records/audio'
catalog=read(lib/'底稿索引.csv')
for k,tid,pid,uid,by,head,lo,hi,part in [
 ('S0965',53852,1122306,16439,'荣誉的骑士',814,816,816,0),
 ('2504-01',549725,5701346,91026,'左右互撸李富贵',342,352,356,0),
 ('2014',5448,99240,7173,'童忠',3724,3732,3732,81),
 ('2014',5448,161899,121,'经略幽燕我童贯',4016,4020,4020,29)]:
 g=raw[tid];r,=[x for x in g['posts'] if int(x['pid'])==pid]
 assert int(r['uid'])==uid
 a=['']+subprocess.check_output(['git','-C',bc,'show',f'{rev}:content/beichao/{tid}.md']).decode().splitlines()
 assert a[head]==by+' 于 '+r['post_time']+' 发表了：'
 assert a[hi+2]=='---------'
 blocks=parse(r['content'])
 assert blocks[{1122306:0,5701346:1,99240:3,161899:1}[pid]:]==a[lo:hi+1:2]
 b=('\n'.join(a[lo:hi+1])+'\n').encode()
 posts.append([k,by,tid,uid,pid,r['post_time'],head,lo,hi,sha(r['content'].encode()),sha(b),url(tid,head,hi)])
 if part:
  x,=[x for x in read(audio/'逐集视频.csv')if x['卷号']=='2014'and int(x['分P'])==part]
  y,=[x for x in read(audio/'底稿对照.csv')if x['卷号']=='2014'and x['原序']==str(part)and x['标题']==a[lo-2]]
  z,=[x for x in catalog if x['卷号']=='2014'and x['原序']==str(part)and x['篇名']==a[lo-2]]
  q=(lib/z['文件']).read_bytes()
  assert sha(b)==y['SHA256']and a[lo-2]in x['标题']and sha(q)==z['SHA256']
  assert q.replace(b'\n\n',b'')==b
  reps.append([k,part,by,a[lo-2],pid,x['分P'],sha(b),sha(q),'仅分段有别'if b!=q else'同字节','已制，不另排',url(tid,head,hi)])
  continue
 if k=='2504-01':
  assert a[350]==blocks[0] and g['author']==uid and b==(v/'cloud/070/2504/附录/002.txt').read_bytes()
  assert a[352].startswith('“同学们') and a[356].endswith('李富贵泪奔')
 else:
  assert [int(q['pid'])for q in g['posts']if q['uid']==uid]==[1118787,1122306,1204483]
  assert '雷吼神医盗泉子'in a[816]and '临高'in a[12]
 f=d/k if make else c/'text'/k
 assert b==(f/('02 整理正文.txt' if make else'manuscript.txt')).read_bytes()==(f/('分章'if make else 'chapters')/'001.txt').read_bytes()==(base/k/'00 存本.txt').read_bytes()
 assert (base/k/f'{pid}.html.txt').read_bytes()==r['content'].encode()
 s=norm(b.decode())
 assert len(s)==(166 if k=='S0965' else 124)
 need.update(s[i:i+15]for i in range(len(s)-14))
 for i in range(lo,hi+1,2):
  a0=a[i]
  assert a0.count('“')==a0.count('”')and not re.search(r'[*�□]',a0)
  lines.append([k,pid,i,i-lo+1,len(''.join(a0.split())),sha(a0.encode()),url(tid,i,i)])
assert len(lines)==4
n=0;seed={s[i:i+8]for s in need for i in range(8)}
for x in catalog:
 f=lib/x['文件']
 if not f.is_file():continue
 b=f.read_bytes();assert sha(b)==x['SHA256']
 t=norm(b.decode('utf-8-sig'));n+=1
 if any(t[i:i+8]in seed for i in range(0,len(t)-7,8)):
  assert not any(t[i:i+15]in need for i in range(len(t)-14)),x['卷号']
assert n==3523
emit('sketches-posts','编号 署名 帖号 账号 发文号 时间 署名行 起行 止行 原发内容SHA256 正文SHA256 来源',posts)
emit('sketches-lines','编号 发文号 原行 选本行 非空白字符 行SHA256 来源',lines)
emit('sketches-audio','卷号 原序 署名 题名 发文号 分P 北朝及已制底稿SHA256 总集SHA256 版本 去向 来源',reps)
print('400 两则四段、两篇已制、总集3523件核验通过')
