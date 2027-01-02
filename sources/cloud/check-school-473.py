"""复算旧页与北朝作者发文的归一差异、分章与附录。用法见本批复核说明。"""
import csv,hashlib,html,json,re,sys,subprocess,unicodedata,difflib,io
from pathlib import Path
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def sha(b):return hashlib.sha256(b).hexdigest()
def size(s):return len(''.join(s.split()))
def parse(x):return html.unescape(re.sub('<[^>]*>','',re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',x)))
def git(d,r,path):return subprocess.check_output(['git','-C',str(d),'show',r+':'+path])
def run(p,v,w,n,alt,make=False):
 tag='473';k='2869-03';c=Path('prep473')if make else p/'sources/cloud'
 d=(c/'raw' if make else v/'cloud/473')/k;z=d/'对照'
 def save(f,b):
  if make:f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
  else:assert f.read_bytes()==b,f
 def table(f,fields,data):
  stream=io.StringIO();wr=csv.writer(stream,lineterminator='\n')
  wr.writerow(fields.split());wr.writerows(data);save(f,stream.getvalue().encode('utf-8-sig'))
 def read(fn):return json.loads((z/f'{fn}.json').read_text())
 rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f';r='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
 src='data/wikitext/香港海军士官学校纪实.txt';md='content/beichao/675032.md'
 page=git(w,rev,src);north=git(n,r,md);altmd=git(alt,'d739be8b7104ac65f39880cc9f0e01a2737dcb7a','content/9025/675032.md')
 url='https://github.com/lzjluzijie/lgqm/blob/'+rev+'/'+src
 link='https://github.com/lzjluzijie/beichao/blob/'+r+'/'+md
 save(z/'灰机原页.txt',page);lines=['']+page.decode().splitlines()
 nl=['']+north.decode().splitlines();al=['']+altmd.decode().splitlines()
 marks=[i for i,l in enumerate(nl)if l.endswith(' 发表了：')]+[len(nl)]
 posts={int(j):x for j,x in read('作者发文').items()}
 assert len(posts)==98 and len(marks)==266 and all(x['uid']==104153 and nl[marks[j]].startswith('丘八秀才 于 ')for j,x in posts.items())
 starts={90:659,93:677,94:688,96:714,97:730,99:770,105:788,106:798,108:816,113:838,115:846,117:872,127:892,139:912,143:926,145:940,153:972,160:988,161:1002,162:1016,170:1054,184:1084,186:1094,193:1110,202:1130,203:1170,210:1192,216:1214,220:1268,226:1296,228:1308,233:1322,235:1338,251:1364,252:1370,253:1404}
 ann=[];ch=[];parts=[];body=[];raw=[];ed=[];loc={};pos=1
 def appendix(title,s,source):
  i=len(ann)+1;b=(s.strip()+'\n').encode();save(d/f'附录/{i:03}.txt',b);ann.append([k,i,title,size(s),sha(b),source])
 def combine(ls):return ('\n\n'.join(ls)+'\n\n').encode()
 patch={736:('方式。','方式。”'),752:('任职。','任职。”'),840:('マスター','習得'),872:('直径10厘米','直径10毫米'),874:('尝”猫尾鞭','尝“猫尾鞭'),1220:('他们是：“','他们是：'),1365:('历史的必然。','历史的必然。”'),1396:('，下面叫到','，“下面叫到')}
 for (j,a),b in zip(starts.items(),list(starts.values())[1:]+[1407]):
  post=posts[j];pid=post['pid'];s=parse(post['content']).strip()
  base=f'{link}#L{marks[j]}-L{marks[j+1]-1}'
  b-=1
  while not lines[b].strip():b-=1
  srcurl=f'{url}#L{a}-L{b}'
  chunk=[];original=[]
  for h in range(a,b+1):
   x=lines[h].strip().replace('<!-- 作者开篇语或 说明 -->','').strip()
   if not x or x.startswith(('<','{{','}}')):continue
   if h==659:x=x.strip('=')
   if h in [998,1051]:
    appendix('李华梅形象借鉴与授权说明' if h==998 else '歌曲提供及翻译署名',x,url+'#L'+str(h));continue
   original.append(x)
   if h in patch:
    u,vv=patch[h];assert x.count(u)==1,(h,x.count(u));x=x.replace(u,vv)
    ed.append([k,h,pid,u,vv,'依原帖和两份论坛文档'if h in (840,872)else '按说话或摘引边界校引号',base])
   chunk.append(x)
   if h==1298:
    y=s.splitlines()[1].strip();assert y.startswith(x)and y==nl[3238].strip()and norm(y)==norm(al[3062])
    missing=y[len(x):].strip();assert size(missing)==195 and len(norm(missing))==183
    assert missing not in page.decode() and missing not in next((v/'library/临高启明同人底稿总集/历史底稿/28xx').glob('2869 *.txt')).read_text()
    chunk.append(missing);save(z/'1298补段.txt',(missing+'\n').encode())
    ed.append([k,h,pid,'本段末无后文','追加原帖同段末195字','北朝3238与9025存页3062行。补段SHA256 '+sha(missing.encode()),base])
  if j in (93,253):
   assert norm(''.join(chunk))==norm(s)
   appendix('选址说明' if j==93 else '军饷说明',combine(chunk).decode(),srcurl);loc[j]='附录';continue
  if j==105:
   m=s.rindex('（接受');appendix('标题更新说明',s[m:],base);s=s[:m]
  if j in (160,162):
   i=998 if j==160 else 1051;assert norm(s).endswith(norm(lines[i]))
   s=norm(s)[:-len(norm(lines[i]))]
  if j==113:assert '習得' in nl[1882] and '習得' in al[1806]
  if j==117:assert all('直径10毫米'in norm(x)for x in [nl[1948],al[1868]])
  assert norm(''.join(chunk))==norm(s),(j,len(norm(''.join(chunk))),len(norm(s)))
  raw.append(combine(original));data=combine(chunk);body.append(data)
  idx=len(body);loc[j]=idx;save(d/f'分章/{idx:03}.txt',data)
  name='（三）' if j==90 else ('战藻录节选' if j==251 else f'（三）续帖 {pid}')
  ch.append([k,idx,name,pos,pos+data.count(b'\n')-1,size(data.decode()),sha(data),base]);pos+=data.count(b'\n')
  parts.append([k,idx,pid,post['post_time'],a,b,len(norm(s)),size(data.decode()),sha(data),srcurl,base])
 assert len(ch)==34 and len(ann)==5 and len(ed)==9
 for name,data in [('00 存本.txt',raw),('02 整理正文.txt',body)]:save(d/name,b''.join(data))
 table(d/'目录.csv','编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源',ch)
 table(d/'附录目录.csv','编号 顺序 分件名 非空白字符 SHA256 来源',ann)
 table(c/'school-parts-473.csv','编号 顺序 发文号 时间 旧页起行 旧页末行 帖文归一 整理字符 分件SHA256 灰机 北朝',parts)
 table(c/'school-edits-473.csv','编号 旧页行 发文号 原位 整理 依据 原帖',ed)
 table(c/'school-posts-473.csv','编号 作者号 发文号 时间 去向 原HTML_SHA256 来源',[[k,x['uid'],x['pid'],x['post_time'],loc.get(j,'前文或回复'),sha(x['content'].encode()),f'{link}#L{marks[j]}-L{marks[j+1]-1}'] for j,x in posts.items()])
 signals=[(127,894,898,'饭前引唱及其间对白'),(162,1020,1046,'引唱与转场，署名另附'),(170,1054,1072,'校歌与场景过渡'),(220,1292,1292,'军乐曲名及阅兵口令')]
 table(c/'school-signals-473.csv','编号 顺序 发文号 旧页起 旧页止 提示 处理 对照',[[k,loc[j],posts[j]['pid'],a,b,l,'原样存档，使用前单审，不配唱',f'{url}#L{a}-L{b}']for j,a,b,l in signals])
 receipts=[];snaps=[]
 for i in range(5):
  obj=read(i);cl=obj['response']['archived_snapshots'].get('closest');target=''
  if cl:
   name,field=('replay','北朝首屏')if i==0 else ('tieba','贴吧首屏')
   rp=read(name);target=rp['u'];assert target==cl['url'].replace('http://web.archive.org','https://web.archive.org')and rp['status']==200
   msgs=read(field);assert len(msgs)==(14 if i==0 else 9)
   for pid,x in msgs.items():
    s=norm(parse(x));base='';ct=0;longest=0
    if i==0:
     y=next(norm(parse(r['content']))for r in posts.values()if str(r['pid'])==pid)
     assert s.endswith(y) and len(s)-len(y)in (0,46)
     ct=longest=len(y);base='同号楼主帖，首帖去注册提示'
    else:
     y=norm(''.join(lines[40:132]))
     blocks=difflib.SequenceMatcher(None,s,y,autojunk=False).get_matching_blocks()
     ct=sum(b.size for b in blocks);longest=max(b.size for b in blocks);base='灰机40至131行，异版'if len(s)>200 else '互动'
    snaps.append([k,i,pid,len(s),ct,longest,base,sha(x.encode()),rp['sha'],target])
  receipts.append([k,i,obj['u'],obj['time'],'20261231','已回读存页' if cl else '未返回快照',sha((z/f'{i}.json').read_bytes()),target])
 assert len(snaps)==23
 table(c/'receipts-473.csv','编号 序 地址 时间 目标日期 结果 回执SHA256 快照',receipts)
 table(c/'school-snapshots-473.csv','编号 查档序 发文号 归一长度 对应字数 最长相同 依据 提取HTML_SHA256 页面SHA256 快照',snaps)
 table(c/'school-sources-473.csv','编号 版本 SHA256',[[k,u,sha(y)] for u,y in [(url,page),(link,north),('https://github.com/lzjluzijie/lgqm-sjk/blob/d739be8b7104ac65f39880cc9f0e01a2737dcb7a/content/9025/675032.md',altmd)]])
 for ls in (raw,body):
  t=b''.join(ls).decode();print(len(ls),size(t),len(norm(t)),t.count('“')-t.count('”'),t.count('‘')-t.count('’'),sha(t.encode()))
if __name__=='__main__':
 if not __debug__:raise SystemExit('请启用断言')
 run(*map(Path,sys.argv[1:]))
