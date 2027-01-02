"""参数私库或 -、补遗库，可另给 --north 北朝原库 --wiki 旧书库 --thread 线程存档。"""
from pathlib import Path
import re,sys,unicodedata,html,csv,argparse,hashlib,subprocess,runpy
assert __debug__
p=argparse.ArgumentParser()
p.add_argument('v',type=Path);p.add_argument('p',type=Path)
for key in ('north','wiki','thread'):p.add_argument('--'+key,type=Path)
p.add_argument('--make',action='store_true')
q=p.parse_args();v=q.v;public=q.p;c=public/'sources/cloud';make=q.make;w=Path('arcs497')if make else c
m=runpy.run_path(str(c/'check-screen-495.py'))
sha=m['sha'];norm=m['norm'];read=m['read'];clean=m['clean'];key='S0777-04'
a='S0777';d=w/key if make else c/'text'/key
def table(path,ls):
 if make:
  with path.open('w',encoding='utf-8-sig',newline='')as f:
   z=csv.DictWriter(f,ls[0],lineterminator='\n');z.writeheader();z.writerows(ls)
 assert ls==read(path),path
def blob(repo,ref,path):return subprocess.check_output(['git','-C',repo,'show',ref+':'+path])
parts=[r for r in read(c/'chapters-020.csv')if r['编号']==a][3:6]
body=(d/('02 整理正文.txt' if make else 'manuscript.txt')).read_bytes()
assert sha(body)=='def4155c4bb09d33ec5789ecbc751dccae0e361fe9a6d70dfd291ffbedb031f2'
x=['']*2543+body.decode().splitlines()
assert len(x)==6253 and not any(x[2544::2]) and all(x[2543::2])
assert [j for j,y in enumerate(x)if '*'in y]==[4035,4055,4085,4147]
assert '这首诗' in ''.join(x[3603:3611]) and '大合唱' in x[3897] and x[3899].startswith('5-9 ')
edits=[(2775,'萨薛子良','薛子良',4722),(4361,'萧李潇侣','李潇侣',7466),(4613,'秋实','袁秋实',7764),(5219,'守统：','黄守统：',8900)]
orig=x[:]
for j,old,new,h in edits:
 assert x[j].startswith(new)
 orig[j]=old+x[j][len(new):]+('袁' if j==4613 else '')
raw=('\n'.join(orig[2543:])+'\n').encode()
assert sha(raw)=='41f267f6b6d447ed8394ce9a9a75f5dbc2563cba70b054da2f5ccb5ce327505f'
if str(v)!='-':
 folder=v/'cloud/020'/a
 assert raw==b''.join((folder/f'分章/{i:03}.txt').read_bytes()for i in (4,5,6))==b''.join((folder/'02 整理正文.txt').read_bytes().splitlines(True)[2542:6252])
ch=[];save=[]
for i,r in enumerate(parts,1):
 lo,hi=int(r['起行']),int(r['止行']);cut=(d/('分章' if make else 'chapters')/f'{i:03}.txt').read_bytes()
 assert cut==('\n'.join(x[lo:hi+1])+'\n').encode()
 assert sha(('\n'.join(orig[lo:hi+1])+'\n').encode())==r['SHA256']
 ch.append(dict(r,编号=key,顺序=str(i),起行=str(lo-2542),止行=str(hi-2542),非空白字符=str(m['length'](cut)),SHA256=sha(cut)))
 save.append(cut)
assert b''.join(save)==body
table(d/'目录.csv' if make else c/'chapters-497.csv',ch)
if make:
 table(d/'来源与校记.csv',[dict(编号=key,作品='临高启明（电视剧版）·第四至六集',署名='ian_958 / 小小脱线君',基线='分集复核497',分类='A',云端存档='公开选本及分章，旧原档保留',选用范围='第4至6集全部135场。按作者集完声明及原发顺序，原缺号不补号',非空白字符='54954',存本SHA256=sha(body),制作核查='仅项目卷1006与题材有关，未见本剧成品，正篇同文保留',来源=parts[0]['来源'].split('#')[0]+'#L2596-L6338',复核说明='保留改编声明索引')])
else:
 assert next(r for r in read(c/'catalog.csv')if r['编号']==key)['存本SHA256']==sha(body)
 assert (c/'text/S0777-01/annex/001.txt').is_file()
segments=[]
for e,lo,end in [(4,2543,3687),(5,3689,5135),(6,5139,6249)]:
 out=[]
 for j in range(lo,end+1,2):
  u=re.match('^'+str(e)+r'-(\d+)',x[j])
  if u or x[j]=='46 百仞城 日内':out.append((j,int(u[1]) if u else 46))
 assert [h for j,h in out]==[h for h in range(1,47 if e!=5 else 46)if (e,h) not in ((4,9),(6,16))]
 for (j,h),(stop,_)in zip(out,out[1:]+[(end+2,0)]):
  segments.append((e,h,j,stop-2,norm(''.join(x[j:stop-1]))))
assert len(segments)==135
if q.wiki or str(v)!='-':
 rawpage=blob(q.wiki,m['WR'],'data/wikitext/临高启明（电视剧版）.txt')if q.wiki else (folder/'对照/原页1.txt').read_bytes()
 wiki=['']+rawpage.decode().splitlines()
 page=[(i,clean(wiki[i]))for i in range(2596,6339)if clean(wiki[i])not in ('','{{Quote|','}}')]
 assert [z for i,z in page]==orig[2543::2]
 loc={2543+2*r:i for r,(i,z)in enumerate(page)}
 assert wiki[14620].startswith('===13-26') and not any('13-27'in z for z in wiki[14620:])
if q.north:
 n=['']+blob(q.north,m['NR'],'content/beichao/737303.md').decode().splitlines()
 pa=[j for j,y in enumerate(n)if y.endswith(' 发表了：')];assert len(pa)==717
 if q.thread:
  thread=m['archive'](q.thread);posts=thread['posts'];assert len(posts)==717
 else:posts=None
 rows=[];which={};claims=[]
 for num,h in enumerate(pa,1):
  if not (3820<=h<=10294 and n[h].startswith('ian_958 于 ')):continue
  t=[(j,n[j])for j in range(h+2,pa[num]-2)if n[j].strip() and '本帖最后由'not in n[j]]
  heads=[]
  for r,(j,y) in enumerate(t):
   u=re.match('^([456])-(\\d+)',y)
   if u or y=='46 百仞城 日内':heads.append((r,int(u[1]) if u else 6,int(u[2]) if u else 46))
  if not heads and num not in (321,407,478):continue
  if posts:
   post=posts[num-1];assert post['uid']==thread['author']
   assert list(map(norm,m['clean_html'](post['content'])))==[norm(y)for j,y in t],num
  if num in (321,407,478):
   phrase={321:'第四集更新完毕',407:'第五集完结',478:'第六集结束'}[num]
   assert phrase in t[0][1]
   if posts:claims.append(dict(集=str(4+len(claims)),序=str(num),发文号=str(post['pid']),页行=str(t[0][0]),说明=phrase,定位=m['NURL']+'#L'+str(t[0][0])))
  for (r,e,z),(end,_,_)in zip(heads,heads[1:]+[(len(t),0,0)]):
   which.setdefault((e,z),[]).append((num,t[r][0],t[end-1][0],norm(''.join(y for j,y in t[r:end]))))
 assert set(which)=={(e,z)for e,z,*_ in segments}
 assert [(k,len(y))for k,y in which.items()if len(y)>1]==[((5,31),2)]
 assert which[5,31][0][3]==which[5,31][1][3]
 for b1,b2 in [((4,8),(4,10)),((6,15),(6,17))]:
  assert which[b1][0][0]+1==which[b2][0][0]
 for e,z,j,end,chunk in segments:
  nums=which[e,z];num,n1,n2,t=nums[0]
  if (e,z)==(5,20):assert '二十一世纪'in chunk and chunk.replace('二十一世纪','二纪')==t and '二\\*\\*\\*纪' in n[7312]
  else:assert t==chunk,(e,z,num)
  if posts:
   rec=dict(集=str(e),场=str(z),母首行=str(j),母末行=str(end),选本首行=str(j-2542),选本末行=str(end-2542),发文序='、'.join(str(i)for i,*_ in nums),发文号='、'.join(str(posts[i-1]['pid'])for i,*_ in nums),北朝=m['NURL']+f'#L{n1}-L{n2}',归一SHA256=sha(chunk),北朝归一SHA256=sha(t))
   rows.append(rec)
 if posts:
  table(w/'landing-scenes-497.csv',rows);table(w/'landing-ends-497.csv',claims)
 if q.wiki or str(v)!='-':
  ls=[]
  for j,old,new,h in edits:
   assert norm(x[j])==norm(n[h]) and norm(x[j])!=norm(orig[j])
   ls.append(dict(母稿行=str(j),选本行=str(j-2542),旧页行=str(loc[j]),原字=old+('…袁' if j==4613 else ''),校字=new+('…' if j==4613 else ''),依据=m['NURL']+'#L'+str(h),原行SHA256=sha(orig[j]),校行SHA256=sha(x[j])))
  table(w/'landing-edits-497.csv',ls)
for (_,_,j,end,z),r in zip(segments,read(w/'landing-scenes-497.csv'),strict=True):assert str(j)==r['母首行'] and str(end)==r['母末行'] and sha(z)==r['归一SHA256']
print('497 第四至六集135场、四处回退及分集指纹核合')
