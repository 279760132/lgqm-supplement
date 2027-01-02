"""按九辑、040、两帖存档和新分件复核段序与底稿范围。"""
import csv,io,hashlib,json,runpy,sys
from pathlib import Path
if not __debug__:raise SystemExit('需要启用断言')
K='S0098';E=K+'-E';F=K+'-F'
def sha(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def read(f):
 with f.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def tab(keys,rows):
 t=io.StringIO();csv.writer(t,lineterminator='\n').writerows([keys.split(','),*rows]);return t.getvalue().encode('utf-8-sig')
def build(c,v,full=True):
 mod=runpy.run_path(str(c/'check-watch-328.py'))
 lib=v/'library/临高启明同人官坛九辑'
 d=lib/'分书/S0098 澳宋故事会'
 base=(d/'02 校读正文.txt').read_bytes()
 assert base==(v/'cloud/040/S0098/00 存本.txt').read_bytes()and sha(base)==mod['OLD']
 assert sha((c/'text/S0098/manuscript.txt').read_bytes())==mod['MOTHER']
 orig=json.loads((v/'records/sources/lg45/21205.json').read_bytes())
 assert orig['posts'][0]['pid']=='532631272' and '二创'in orig['posts'][0]['txt']
 src={x['发文号']:x for x in read(c.parent/'collection-9-parts.csv')if x['编号']==K and x['分区']=='正文'}
 out={};rr=[];edges=[];comp=[];data={}
 for key,num,pid,lo,hi,desc in [(E,5,'532631435',291,355,'太行山上'),(F,7,'532631614',411,521,'第一章（连载中）')]:
  row=src[pid];a,=[r for r in orig['posts'] if r['pid']==pid]
  assert row['署名']==a['by']=='邓子睿' and a['imgs']==0 and str(a['n'])==row['楼层']
  b=next((d/'分件').glob(f'{num:03} *')).read_bytes()
  assert sha(b)==row['分件 SHA-256']and b==b''.join(base.splitlines(True)[lo-1:hi])
  lines=[(i,x.strip())for i,x in enumerate(a['txt'].splitlines(),1)if x.strip()]
  old=b.decode().splitlines()
  if key==E:
   assert lines[1][1]==old[0]=='〔卷首引唱略〕'and lines[2][1]=='9.29'
   raw=lines[3:];offset=2;body=b.split(b'\n\n',1)[1]
   assert body.decode().startswith('山风')and '澳宋华北先遣指挥部'in old[-1] and old[-1].endswith('悄然酝酿。')
   assert b'**'not in body and body.decode().count('“')==body.decode().count('”')==35
  else:
   assert lines[1][1]=='10.1'and old[4]=='【连载中】第一章'
   raw=lines[2:];offset=0;body=b
   assert all(x.count('"')%2==0 for x in old)and '不合格轴承'in old[-1]
  u=row['阅读地址'];title='澳宋故事会·'+row['分件名'].strip('《》')
  assert len(raw)==(32 if key==E else 56)
  assert [x for i,x in raw]==[x for x in old[offset:]if x.strip()]
  assert all(old[j]==''for j in range(1,len(old),2))
  for z,(i,x) in enumerate(raw):
   j=z*2+offset
   assert x==old[j]
   rr.append([key,pid,i,lo+j,j+1,j+1-offset,len(''.join(x.split())),sha(x.encode()),u])
  edges.append([key,pid,a['date'],lines[0][1],a['n'],num,lo,hi,offset+1,len(old),size(b),size(body),sha(b),sha(body),u])
  if key==E:
   scope='九辑第5件故事全篇，另记卷首引唱位置';cl='A';store='公开选本及分章，原存档保留'
  else:
   scope='九辑第7件引文及第一章，续文待寻';cl='D';store='私库存本'
  data[key]=(body,title,scope,cl,store,u)
  if full:
   hits,stats=mod['project'](body,v,key)
   assert sum(x[1] for x in stats.values())==3523
   print(key,'总集同文',[(x[1],x[2],x[6])for x in hits][:8])
   assert not hits
   s=mod['norm'](body.decode())
   for j in mod['REFS']+['S0098-D']+list(mod['PRIV']):
    q=mod['PRIV'].get(j)
    if q is None:f=c/'text'/j/'manuscript.txt'
    elif q.isdigit():f=v/'cloud'/q/j/'02 整理正文.txt'
    else:f,=(v/'library'/('临高启明同人官坛'+q)/'分书').glob(j+' */02*.txt')
    other=f.read_bytes();y=mod['norm'](other.decode('utf-8-sig'))
    i,h,m=mod['longest'](s,y)
    comp.append([key,j,sha(other),i,h,m,sha(s[i:i+m].encode()),'已见项目成品'if j in mod['DONE'] else '同署对照'])
 out['lines']=tab('编号,发文号,提取行,九辑连续行,原分件行,整理行,非空白字符,行SHA256不含换行,来源',rr)
 out['source']=tab('编号,发文号,发表时间,编注,楼层,九辑分件,原合稿起行,原合稿末行,选用原分件起行,选用原分件末行,原字符,整理字符,原件SHA256,整理SHA256,来源',edges)
 if full:out['compare']=tab('编号,对照号,对照稿SHA256,本稿归一偏移,对照归一偏移,最长连续相同,相同段SHA256,项目状态',comp)
 return out,data
if __name__=='__main__':
 c,v=map(Path,sys.argv[1:3]);out,data=build(c,v,'--all'in sys.argv)
 for name,b in out.items():assert (c/('taihang-'+name+'-331.csv')).read_bytes()==b
 for k,(b,*rest) in data.items():
  d=c/'text'/k if k==E else v/'cloud/331'/k
  assert b==(d/('manuscript.txt'if k==E else '02 整理正文.txt')).read_bytes()==(d/('chapters'if k==E else '分章')/'001.txt').read_bytes()
  assert sha(b)==next(x['整理SHA256']for x in read(c/'editions-331.csv')if x['编号']==k)
 print('331 两帖88段、九辑、040和分件核合')
