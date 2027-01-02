"""复算旧页与北朝作者发文的归一差异、分章与附录。用法见本批复核说明。"""
import csv,hashlib,html,json,re,sys,subprocess,unicodedata,difflib,io
from pathlib import Path
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def sha(b):return hashlib.sha256(b).hexdigest()
def size(s):return len(''.join(s.split()))
def parse(x):return html.unescape(re.sub('<[^>]*>','',re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',x)))
def git(d,r,path):return subprocess.check_output(['git','-C',str(d),'show',r+':'+path])
def run(tag,p,v,n,w,make=False):
 case=tag=='469'
 parent,book,tid,uid,last,old=('2149','人肉重案侦破记',754901,99212,963,'030') if case else ('2604','焚楼',753242,50599,1655,'026')
 k=parent+'-01'
 c=p/'sources/cloud'
 root=Path('case'+tag) if make else c
 d=(root/'raw' if make else v/'cloud'/tag)/k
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
 postfile=d/'对照/楼主发文.json'
 if make:
  t=json.loads(Path('novels469',str(tid)).read_text())
  posts={str(j):x for j,x in enumerate(t['posts'])if x['uid']==uid}
  save(postfile,(json.dumps(posts,ensure_ascii=False,indent=1)+'\n').encode())
 else:posts=json.loads(postfile.read_text())
 marks=[i for i,l in enumerate(['']+north.decode().splitlines())if l.endswith(' 发表了：')]
 assert len(marks)==(77 if case else 581)
 marks.append(len(north.decode().splitlines())+1)
 ids=[int(j)for j,x in posts.items()if size(parse(x['content']))>600]
 if not case:ids.insert(21,ids[20])
 assert len(ids)==(25 if case else 26),ids
 raw=[];body=[];ann=[];chap=[];parts=[];aliases=[];diff=[];pos=1
 heads=[i for i,x in enumerate(lines)if x.startswith('==')]+[len(lines) if case else 1799]
 def appendix(name,s,source):
  z=len(ann)+1;b=(s.strip()+'\n').encode()
  save(d/f'附录/{z:03}.txt',b)
  ann.append([k,z,name,size(s),sha(b),source])
 appendix('群友素材、说明及图题' if case else '与人到中年的关系','\n'.join(lines[37:56] if case else lines[39:40]),url+('#L37-L55' if case else '#L39'))
 with (c/f'chapters-{old}.csv').open(encoding='utf-8-sig')as f:existing=iter([x for x in csv.DictReader(f)if x['编号']==parent])
 for i,(j,a,b) in enumerate(zip(ids,heads,heads[1:]),1):
  post=posts[str(j)];pid=post['pid'];s=parse(post['content']).strip()
  assert post['uid']==uid
  base=f'{link}#L{marks[j]}-L{marks[j+1]-1}'
  if not case and i==11:
   start=s.index('第十一章');appendix('第十一章地名说明',s[:start],base);s=s[start:]
  if not case and i in (21,22):
   start=re.search(r'二十二章\s*追杀',s).start();s=s[:start] if i==21 else s[start:]
  title=lines[a].strip('= ').strip()
  b=min(b-1,last if case or i<26 else 1798)
  while not lines[b].strip():b-=1
  other=(case and 14<=i<=17)or i==26
  chunk=[];skip=False
  for h in range(a+1,b+1):
   l=lines[h].strip()
   if l=='<blockquote>':skip=h
   elif l=='</blockquote>':
    if not other:appendix(title+'附注','\n'.join(x for x in lines[skip+1:h] if not x.startswith(('<div','</div'))),f'{url}#L{skip}-L{h}')
    skip=False
   elif l and not skip:chunk.append(l)
  assert not skip
  srcurl=f'{url}#L{a}-L{b}'
  val='\n\n'.join([title,*chunk])+'\n\n';data=val.encode()
  if not other:raw.append(data)
  if case and i==19:
   stamp='2018年7月12日 (四) 23:00 (CST)'
   assert val.count(stamp)==1 and '噼哩噼啪~~~大雨终于落下' in s
   val=val.replace(stamp,'~~~');data=val.encode()
  if not case and i in (18,20):
   revised=[t.strip() for t in parse(re.sub(r'(?i)</div>|<br\s*/?>','\n',post['content'])).splitlines()if t.strip()]
   assert norm(revised[0])==norm(title) and norm(''.join(revised))==norm(s)
   val='\n\n'.join([title,*revised[1:]])+'\n\n';data=val.encode()
   assert norm(val)==norm(s)
   srcurl=base
  if other:
   prev=next(existing);key=parent;idx=int(prev['顺序']);digest=prev['SHA256']
  else:
   key=k;idx=len(chap)+1;digest=sha(data)
   save(d/f'分章/{idx:03}.txt',data);body.append(data)
   chap.append([k,idx,title,pos,pos+val.count('\n')-1,size(val),digest,srcurl]);pos+=val.count('\n')
  x=norm(''.join(chunk));y=norm(s)
  matched=0
  for op,u,z,g,h in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes():
   if op=='equal':matched+=z-u;continue
   diff.append([key,i,pid,op,u,z,g,h,sha(x[u:z].encode()),sha(y[g:h].encode())])
   if make and (u!=z or (g>0 and h<len(y))):print(i,op,u,x[u:z][:14],g,y[g:h][:14])
  parts.append([key,i,title,idx,a,b,pid,post['post_time'],len(x),len(y),matched,digest,srcurl,base])
 for j,x in posts.items():
  h=int(j);aliases.append([k,tid,uid,x['pid'],x['post_time'],sha(x['content'].encode()),'、'.join(str(i)for i,z in enumerate(ids,1)if h==z)or'说明或回复',f'{link}#L{marks[h]}-L{marks[h+1]-1}'])
 data=b''.join(body)
 save(d/'00 存本.txt',b''.join(raw));save(d/'02 整理正文.txt',data)
 table(d/'目录.csv','编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源',chap)
 table(d/'附录目录.csv','编号 顺序 分件名 非空白字符 SHA256 来源',ann)
 table(root/f'case-parts-{tag}.csv','编号 原序 原题 分件 起行 止行 发文号 发文时间 页文归一 帖文归一 相同归一 分件SHA256 灰机 北朝',parts)
 table(root/f'case-posts-{tag}.csv','编号 主题号 作者号 发文号 时间 原HTML_SHA256 原序 北朝',aliases)
 table(root/f'case-diff-{tag}.csv','编号 原序 发文号 差异 页起 页止 帖起 帖止 页SHA256 帖SHA256',diff)
 table(root/f'case-sources-{tag}.csv','编号 来源 SHA256',[[k,url,sha(page)],[k,link,sha(north)],[k,'作者发文',sha(postfile.read_bytes())]])
 rec=Path('case472/records') if make else v/'cloud/472/records'
 receipts=[];lookup={str(z[6]):z[1]for z in parts};snap=[]
 author={str(x['pid']):norm(parse(x['content']))for x in posts.values()}
 for index in range(8):
  receipt=(rec/f'{index}.json').read_bytes();rr=json.loads(receipt)
  closest=rr.get('response',{}).get('archived_snapshots',{}).get('closest')
  verdict='本次未返回快照';target=''
  if index==0:
   assert '503' in rr['exception'];verdict='存档服务HTTP 503'
  elif index in (5,7):
   name='replay' if index==5 else 'replay2'
   resp=json.loads((rec/(name+'.json')).read_text())
   target=resp['u']
   assert resp['status']==200 and target==closest['url'].replace('http://web.archive.org','https://web.archive.org')
   verdict='已取存页并核对楼主发文'
   ids0=json.loads((rec/(name+'-author.json')).read_text())
   assert len(ids0)==(30 if index==5 else 3)
   for pid,html0 in ids0.items():
    x=norm(parse(html0));y=author[pid];n0=len(x)-len(y)
    assert n0==(46 if pid=='11675149' else 0) and x[n0:]==y
    snap.append([k,index,pid,lookup.get(pid,'说明或回复'),n0,len(y),sha(y.encode()),resp['sha'],target+'#pid'+pid])
  else:assert not closest and rr['response']['archived_snapshots']=={}
  receipts.append([rr['k'],index,rr['u'],rr['time'],'20261231',verdict,sha(receipt),target])
 assert {r[3]for r in snap if type(r[3])==int}==set(range(1,15))
 table(root/'receipts-472.csv','编号 序 地址 时间 目标日期 结果 回执SHA256 快照',receipts)
 table(root/'case-snapshots-472.csv','编号 查档序 发文号 原序 网页提示归一字 归一字 归一SHA256 回放页面SHA256 来源',snap)
 print(tag,len(chap),len(ann),len(aliases),len(diff),size(data.decode()),len(norm(data.decode())),sum(r[8]for r in parts),sum(r[10]for r in parts),sha(data))
if __name__=='__main__':
 if not __debug__:raise SystemExit('请启用断言')
 run(Path(__file__).stem.split('-')[-1],*map(Path,sys.argv[1:]))
