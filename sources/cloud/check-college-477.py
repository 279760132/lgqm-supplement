"""复算旧页与北朝作者发文的归一差异、分章与附录。用法见本批复核说明。"""
import csv,hashlib,html,json,re,sys,subprocess,unicodedata,difflib,io
from pathlib import Path
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def sha(b):return hashlib.sha256(b).hexdigest()
def size(s):return len(''.join(s.split()))
def parse(x):return html.unescape(re.sub('<[^>]*>','',re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',x)))
def git(d,r,path):return subprocess.check_output(['git','-C',str(d),'show',r+':'+path])
def run(p,v,w,n,make=False):
 k='2875-14';tid=708713;book='高等教育同人';c=p/'sources/cloud';root=Path('school477')if make else c
 d=(root/'raw' if make else v/'cloud/477')/k
 def save(f,b):
  if make:f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
  else:assert f.read_bytes()==b,f
 def table(f,fields,data):
  stream=io.StringIO();wr=csv.writer(stream,lineterminator='\n')
  wr.writerow(fields.split());wr.writerows(data);save(f,stream.getvalue().encode('utf-8-sig'))
 rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f';r='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
 src=f'data/wikitext/{book}.txt';md=f'content/beichao/{tid}.md'
 page=git(w,rev,src);north=git(n,r,md)
 url='https://github.com/lzjluzijie/lgqm/blob/'+rev+'/'+src
 link='https://github.com/lzjluzijie/beichao/blob/'+r+'/'+md
 save(d/'对照/灰机原页.txt',page)
 lines=['']+page.decode().splitlines()
 def copy(f):
  g=d/'对照'/f
  if make:save(g,(root/f).read_bytes())
  return json.loads(g.read_text())
 posts=copy('authorposts.json')
 ps={x['j']:x for x in posts if x['tid']==tid}
 assert len(posts)==80 and len(ps)==45 and len(set(x['tid'] for x in posts))==10 and all(x['uid']==107597 for x in posts)
 md=['']+north.decode().splitlines()
 marks=[i for i,l in enumerate(md)if l.endswith(' 发表了：')]+[len(md)]
 assert len(marks)==214
 def loc(j):return link+f'#L{marks[j]}-L{marks[j+1]-1}'
 idx=[0,12,32,62,65,66,67,77,86,91,113,122,132,147,178,185,206]
 table(root/'college-posts-477.csv','主题 题名 UID 发文号 时间 归一字数 节序 对照 原帖',[[x['tid'],x['title'],x['uid'],x['pid'],x['post_time'],len(norm(parse(x['content']))),idx.index(x['j'])+1 if x['tid']==tid and x['j']in idx else '',loc(x['j']) if x['tid']==tid else '',f"https://bbs.northdy.com/forum.php?mod=redirect&goto=findpost&pid={x['pid']}&ptid={x['tid']}"] for x in posts])
 a=[];parts=[];ann=[];ed=[];body=[];old=[];pos=1
 for h,j in enumerate(idx,1):
  f=v/'cloud/033/2875'/(f'分章/{h:03}.txt'if h<=13 else f'附录/{h-10:03}.txt')
  src=f.read_text();s=norm(src);q=norm(parse(ps[j]['content']))
  assert s in q
  diff=q.replace(s,'',1)
  assert len(diff)=={10:43,11:69,16:4,17:2}.get(h,0)
  a.append([h,src.splitlines()[0],ps[j]['pid'],ps[j]['post_time'],len(s),len(q),sha(f.read_bytes()),{10:'两条注释',11:'题前日期与KAM注',16:'未完待续',17:'题前日期'}.get(h,'一致'),loc(j)])
  if h<=13:continue
  old.append(src);lo,hi=[(380,394),(397,414),(417,423),(425,433)][h-14]
  for i in range(lo,hi+1):
   if not lines[i] or lines[i].startswith('<'):continue
   y=lines[i].strip('=')
   assert src.count(y)==1
   if i not in [384,388,390,392,394,406,408,410,412,414,427,429,433]:continue
   z=list(y);ls=[m.start()for m in re.finditer('[“”"]',y)]
   rep={390:'“”“‘’”',406:'“”“',408:'“',410:'“',412:'“',414:'“'}.get(i,'“”'*(len(ls)//2))
   for l,r in zip(ls,rep,strict=True):
    if z[l]!=r:ed.append([h,i,l+1,z[l],r,'套引' if i==390 else '信文分段' if 406<=i<=414 else '发言或称谓边界',url+f'#L{i}']);z[l]=r
   if i==414:ed.append([h,i,len(y)+1,'无','”','信末省略号后收引',url+'#L414']);z.append('”')
   src=src.replace(y,''.join(z))
  assert norm(src)==s and src.endswith('\n')
  b=src.encode();body.append(src);save(d/f'分章/{h-13:03}.txt',b)
  end=pos+len(src.splitlines())-1
  parts.append([k,h-13,src.splitlines()[0],pos,end,size(src),sha(b),url+f'#L{lo}-L{hi}']);pos=end+1
 for j,name,s in [(181,'第十五节补写说明',parse(ps[181]['content']).strip()),(185,'第十六节末标记','（未完待续）'),(206,'第十七节题前日期','1.9'),(210,'后续写作答复',parse(ps[210]['content']).strip())]:
  assert s in parse(ps[j]['content'])
  b=(s+'\n').encode();o=len(ann)+1
  save(d/f'附录/{o:03}.txt',b);ann.append([k,o,name,size(s),sha(b),loc(j)])
 table(d/'附录目录.csv','编号 顺序 分件名 非空白字符 SHA256 来源',ann)
 table(d/'目录.csv','编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源',parts)
 table(root/'college-edits-477.csv','节序 原行 行内序 原字 校字 依据 来源',ed)
 table(root/'college-parts-477.csv','节序 题名 发文号 时间 本文归一 发文归一 原稿SHA256 正文外 对照',a)
 save(d/'00 存本.txt',''.join(old).encode());save(d/'02 整理正文.txt',''.join(body).encode())
 rr=[]
 for i in range(5):
  x=copy(f'records/{i}.json');r=x['response'];z=r['archived_snapshots'].get('closest',{})
  if i==1:
   g=copy('records/replay.json');assert g['size']==21215 and g['status']==200 and z['timestamp']=='20180226014458'
  rr.append([x['time'],x['u'],z.get('url',''),g['sha'] if i==1 else '', '停机维护提示，无正文'if i==1 else r.get('error',{}).get('code','无快照')])
 table(root/'receipts-477.csv','时间 请求 快照 响应SHA256 结果',rr)
 print(len(ed),size(''.join(body)),sha(''.join(body).encode()))
if __name__=='__main__':run(*map(Path,sys.argv[1:5]),make='--make'in sys.argv)
