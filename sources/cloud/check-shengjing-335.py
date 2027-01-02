"""按北朝固定发文回验盛京存稿。可加 --scan 和 thread.jsonl 的 gzip 副本复核署名检索。"""
import csv,gzip,html,json,hashlib,re,subprocess,sys,io
from pathlib import Path
if not __debug__:raise SystemExit('需启用断言')
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def sha(x):return hashlib.sha256(x.encode()if isinstance(x,str)else x).hexdigest()
def trim(x):return ''.join(x.split())
def table(h,r):
 s=io.StringIO();csv.writer(s,lineterminator='\n').writerows([h.split(','),*r]);return s.getvalue().encode('utf-8-sig')
def show(p,ref,f):return subprocess.check_output(['git','-C',p,'show',ref+':'+f]).decode().splitlines()
def ref(t,a,b):return f'https://github.com/lzjluzijie/beichao/blob/{N}/content/beichao/{t}.md#L{a}-L{b}'
def clean(x):return html.unescape(re.sub('(?is)<[^>]*>','',re.sub('(?is)<blockquote.*?</blockquote>','',x))).strip()
def scan(path):
 ids=set();ts=set();tower=set();found=[];d=hashlib.sha256();witness={}
 for line in gzip.open(path):
  d.update(line)
  if b'"uid": 4454,'not in line and b'779685'not in line:continue
  t=json.loads(line);tid=t['tid']
  for i,a in enumerate(t['posts'],1):
   if a['uid']==4454:
    ids.add(a['pid']);ts.add(tid);x=clean(a['content'])
    if '小紫明楼'in x:tower.add(a['pid'])
    if re.search('驸|駙|巩永固|鞏永固',x):found.append(a['pid'])
   elif a['pid']!=12520636:continue
   if tid in (639494,522458,763263,567909,779685):witness[str(a['pid'])]=[tid,i,a]
 assert d.hexdigest()=='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
 assert len(ids)==3270 and len(ts)==984 and tower=={5695978} and not found
 return witness
def build(v,w,n,book):
 wiki=show(w,W,'data/wikitext/盛京的幕间.txt')
 assert '未完结'in wiki[25]
 d=v/'cloud/036/2656'
 raw=(d/'02 整理正文.txt').read_bytes();ls=raw.decode().splitlines()
 assert sha(raw)=='cbd8412cb2f4439f748c56fb8faa9cac2ceef9510e71b760a8929f053391e0d0'
 assert raw==b''.join((d/f'分章/{j:03}.txt').read_bytes()for j in range(1,10))
 posts=[];rows=[];cached={}
 def record(pid,role):
  tid,i,a=book[str(pid)]
  if tid not in cached:cached[tid]=show(n,N,f'content/beichao/{tid}.md')
  z=cached[tid];loc=[k for k,x in enumerate(z,1)if '发表了：'in x]+[len(z)+1]
  l,h=loc[i-1],loc[i]-1;author=z[l-1].split(' 于')[0]
  assert a['pid']==pid and a['post_time']in z[l-1]
  assert (a['uid']==4454 and author=='真红骑士')if pid!=12520636 else a['uid']==103618
  posts.append([tid,pid,i,author,a['post_time'],role,sha(a['content']),ref(tid,l,h)])
  return trim(clean(a['content']))
 specs=[(1,36,14,8216020),(31,92,1668,8651005),(43,114,1978,8885954),(47,121,2046,9065616),(59,135,2344,9071663),(65,143,2756,9076018),(77,157,2926,9101749),(103,186,3320,9533124),(125,210,3594,9856514)]
 changed=[];bodies=[]
 for j,(start,u,z,pid)in enumerate(specs,1):
  text=record(pid,'正文第'+str(j)+'件');part=[]
  for i in range(start,specs[j][0]if j<9 else 136,2):
   y=u+i-start+(3 if j==1 and i!=1 else 0);r=z+i-start
   a=trim(wiki[y-1].split('<!--')[0]);b=trim(cached[639494][r-1]);x=trim(ls[i-1])
   assert a==b and b in text,(i,r,y)
   if a!=x:
    changed.append(i)
    if i in (111,135):assert x.replace('”','“')==a
    else:assert a.replace('‘‘','“',1).replace('‘‘','”',1)==x,(i,a[:12])
   rows.append([j,i,pid,r,y,len(x),sha(ls[i-1]),sha(a),'旧选本引号调整' if a!=x else '去空白一致',ref(639494,r,r)])
   part.append(b)
  assert ''.join(part)in text,j
  bodies.append(text)
 assert changed==[53,65,67,77,111,135]and len(rows)==68
 assert '待续'in bodies[0]and '重置第三版'in bodies[0]and '重写'in bodies[1]
 for j,text in enumerate([bodies[0],bodies[1],record(8573725,'引文设定，另存附录')],1):
  assert trim((d/f'附录/{j:03}.txt').read_text()).replace('说明：','说明')in text
 for pid in (9893095,9895216,9898871,9898995,9899632,9899637):record(pid,'演示后作者回复，非续篇')
 assert '小紫明楼'in record(5695978,'南明黄昏预告')and '紫明楼'not in ''.join(bodies)
 assert '盛京站'in record(6230069,'贸易讨论')
 for pid in (12007115,12007233):assert '奏销案'in record(pid,'税务讨论，无驸马篇正文')
 assert '明朝驸马'in record(12520636,'异署仿写，称谓命中')
 return {'shengjing-lines-335.csv':table('分件,选本行,固定发文,北朝行,灰机行,非空白字符,选本行SHA256,原行去空白SHA256,核对,原行链接',rows),'shengjing-posts-335.csv':table('主题,固定发文,存档序,署名,发文时间,范围,HTML内容SHA256,原帖存档',posts)}
if __name__=='__main__':
 c,v,w,n=map(Path,sys.argv[1:5]);f=v/'cloud/335/发文存档.json'
 book=json.loads(f.read_text())
 if '--scan'in sys.argv:
  full=scan(sys.argv[-1]);assert all(full[k]==a for k,a in book.items())
 for fn,buf in build(v,w,n,book).items():assert (c/fn).read_bytes()==buf
 print('335 盛京九件、三附录、68行及21次发文已核')
