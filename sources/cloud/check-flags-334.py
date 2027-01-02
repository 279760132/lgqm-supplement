"""第334批，校回帖边界、作者解释与南明黄昏前五节。"""
from pathlib import Path
import csv,hashlib,json,subprocess,sys,io,re,difflib,unicodedata,html,runpy
if not __debug__:raise SystemExit('需要断言')
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
key='S0946'
def sha(x):return hashlib.sha256(x.encode()if isinstance(x,str)else x).hexdigest()
def show(p,ref,f):return subprocess.check_output(['git','-C',p,'show',ref+':'+f]).decode().splitlines()
def ref(t,a,b):return f'https://github.com/lzjluzijie/beichao/blob/{N}/content/beichao/{t}.md#L{a}-L{b}'
def table(h,r):
 s=io.StringIO();csv.writer(s,lineterminator='\n').writerows([h.split(','),*r]);return s.getvalue().encode('utf-8-sig')
def norm(x):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',x).casefold())or x
def clean(x):return re.sub('<[^>]+>','',x).strip(" ='　\t")
def trim(x):return ''.join(x.split())
def build(v,w,n,books):
 texts={};locs={};records=[]
 def record(t,num,desc):
  t=str(t);r=books[t][str(num)]
  if t not in texts:
   texts[t]=show(n,N,'content/beichao/'+t+'.md')
   locs[t]=[i for i,x in enumerate(texts[t],1)if '发表了：' in x]+[len(texts[t])+1]
  p=locs[t][num-1];h=locs[t][num]-1
  a=texts[t][p-1].split(' 于')[0]
  assert r['post_time'] in texts[t][p-1]
  if num not in [40,53]:assert a=='真红骑士' and r['uid']==4454
  else:assert a=={40:'念力',53:'sail2galaxy'}[num]
  records.append([t,num,r['pid'],a,r['post_time'],p,h,sha(r['content']),desc,ref(t,p,h)])
  return r
 for j,l in [(1,'提纲，含秋粮案'),(8,'灵感所指'),(58,'李自成设定，不入短文'),(59,'笔记正文'),(61,'作者答疑，单列')]:record(223411,j,l)
 a=texts['223411'];b=books['223411']['59']
 assert b['pid']==4078841 and books['223411']['61']['pid']==4081578
 story=html.unescape(b['content'].replace('<br>','\n')).strip()+'\n'
 assert story=='\n'.join(a[703:706])+'\n'and len(trim(story))==155
 note='\n'.join(a[729:734])+'\n'
 assert trim(note)==trim(re.sub('(?is)<[^>]*>','',re.sub('(?is)<blockquote.*?</blockquote>','',books['223411']['61']['content'])))
 assert '笔记'in note and '恶搞'in note
 for idx,desc in [(53,'sail2galaxy较早设想，首段有同文'),(77,'答复五行旗讨论，不能据此确认改编关系'),(92,'同署复发，去前引'),(94,'较早解释，较后版少末段')]:
  record(223449,idx,desc)
 y=texts['223449']
 assert story=='\n'.join(y[1103:1106])+'\n'
 assert note.startswith('\n'.join(y[1129:1132])+'\n')
 assert books['223449']['92']['pid']==4078876
 old=norm(y[613]);start=norm(a[703])
 matches=difflib.SequenceMatcher(None,start,old,autojunk=False).get_matching_blocks()
 assert max(r.size for r in matches)==50
 for num in [1,14,34,40,41,47,52,57,59,67,92,95,112,114,117,190,219]:
  record(522458,num,{40:'念力回复，非作者预告',190:'预告秋赋案',219:'作者谈盛京设想'}.get(num,'正文及章间说明'))
 record(10396,604,'作者回帖用《最长的一天》，主题作《漫长的一天》')
 record(763263,8,'税务讨论，仅一句历史参照')
 assert '最长的一天' in texts['10396'][5035] and '漫长的一天' in texts['10396'][3]
 u=texts['522458']
 assert '少侠们的结局' in u[457]and '念力' in u[481]and '预告' in u[393]
 assert '这一部分明天完结' in u[1513] and '下周进入' in u[1559]
 wiki=show(w,W,'data/wikitext/南明黄昏.txt')
 d=v/'cloud/023/2233';main=(d/'02 整理正文.txt').read_bytes()
 assert sha(main)=='dae9fd76af565ffff58908b3f89dda93db733ac0bddd8ecdaa5a389166e083d9'
 assert main==b''.join(f.read_bytes()for f in sorted((d/'分章').glob('*.txt')))
 rows=[];ls=main.decode().splitlines()
 skip={226,228,230,232,310,312,346,348}
 ww=[(i,clean(wiki[i-1]))for i in range(165,495)if i not in skip and clean(wiki[i-1])]
 assert len(ww)==156 and '少侠' in wiki[229]
 ranges=[(1,1,14),(3,1,16),(5,1,16),(7,1,18),(13,14,140),(31,0,0),(47,34,378),(61,41,488),(115,47,592),(135,52,660),(167,57,756),(213,0,0),(215,59,820),(235,67,914),(251,92,1212),(263,95,1258),(277,112,1476),(287,114,1502),(299,117,1546)]
 for (i,x),(y,raw) in zip([(i,x)for i,x in enumerate(ls,1)if x],ww,strict=True):
  z=trim(raw.replace('[[','').replace(']]',''))
  assert trim(x)==('“' if i==287 else '')+z,(i,y)
  start,num,first=max(q for q in ranges if q[0]<=i)
  if num:
   line=first+i-start;pid=books['522458'][str(num)]['pid']
   check=ls[2]+ls[4] if i in (3,5) else x
   assert trim(check.rstrip('.') if i==7 else check)==trim(u[line-1]),(i,line)
   memo={3:'同一行上半',5:'同一行下半',7:'原帖无末点',287:'北朝有开引，023已补'}.get(i,'同文')
  else:
   pid=line='';memo='标题见前帖预告' if i==213 else '第二题按旧页，未见同段'
   if i==213:assert x in u[803]
  rows.append(['2233',i,y,pid,line,sha(x),memo,ref(522458,line,line)if line else ''])
 assert sum(bool(r[3])for r in rows)==147
 trial=[];new=ls[:]
 for i,source,target,why in [(7,'幸存的的','幸存的','叠字'),(53,'巡洋舰是是','巡洋舰是','叠字'),(83,'但是但是','但是','复词连用'),(147,'再次再次','再次','复词连用'),(301,'消息传来的消息','消息传来','消息重复')]:
  x=ls[i-1];assert x.count(source)==1
  j=x.index(source);new[i-1]=x.replace(source,target)
  assert new[i-1][:j]+source+new[i-1][j+len(target):]==x
  trial.append(['2233',i,j+1,source,target,why,sha(x),sha(new[i-1])])
 assert '100MM血液'in ls[132]and '100MM血液'in u[609]
 tables={'lines':table('编号,023行,旧页行,北朝PID,北朝行,原行SHA256,说明,北朝出处',rows),'posts':table('主题,备份序,PID,署名,时间,起行,止行,发文SHA256,范围,出处',records),'trial':table('编号,023行,首位,原字,备校,依据,原行SHA256,试校行SHA256',trial)}
 return tables,story.encode(),note.encode(),('\n'.join(new)+'\n').encode()
if __name__=='__main__':
 c,v,w,n=map(Path,sys.argv[1:5]);d=v/'cloud/334'
 tabs,b,y,trial=build(v,w,n,json.loads((d/'发文存档.json').read_bytes()))
 for k,t in tabs.items():assert (c/f'flags-{k}-334.csv').read_bytes()==t
 assert b==(d/key/'00 存本.txt').read_bytes()==(c/'text'/key/'manuscript.txt').read_bytes()==(c/'text'/key/'chapters/001.txt').read_bytes()
 assert y==(d/key/'附录/001.txt').read_bytes() and trial==(d/'2233/五处备校.txt').read_bytes()
 if '--all' in sys.argv:
  mod=runpy.run_path(str(c/'check-watch-328.py'))
  hits,stats=mod['project'](b,v,key)
  assert not hits and sum(x[1]for x in stats.values())==3523
 print('334 两段文、作者答复、前五节156行及5处备校核合')
