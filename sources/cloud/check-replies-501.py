"""python3 check-replies-501.py 公库 私库 北朝库 北朝镜像库"""
from pathlib import Path
import sys,re,html,hashlib,csv,json,subprocess,unicodedata
if not __debug__:raise SystemExit('需启用断言')
REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def unpack(s):
 s=re.sub(r'(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',s)
 return [i.strip()for i in html.unescape(re.sub(r'<[^>]+>','',s)).splitlines()if i.strip()]
def rows(p):
 with p.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def view(repo,rev,path):
 return ['']+subprocess.check_output(['git','-C',repo,'show',rev+':'+path]).decode().splitlines()
def write(p,rs):
 with p.open('w',encoding='utf-8-sig',newline='')as h:
  w=csv.DictWriter(h,list(rs[0]),lineterminator='\n');w.writeheader();w.writerows(rs)
def run(p,v,n,m,make):
 c=p/'sources/cloud';src=Path('dig501')if make else v/'cloud/501';target=src if make else c
 allrows=[];links=[]
 for k,tid,pid,author,lo,hi,mirror,index,places in [
 ('S0975',125419,3134225,'钟利时',102,118,96,5,[(3,36),(5,90),(12,196),(15,244),(16,260),(18,304)]),
 ('S0976',726852,10830102,'NuteGunray',216,224,204,18,[(18,214),(20,240),(22,266)])]:
  d=src/k;raw=d/'原帖与同署.json'
  a=view(n,REV,f'content/beichao/{tid}.md');b=view(m,M,f'content/9025/{tid}.md')
  if make:
   (d/'分章').mkdir(parents=True,exist_ok=True)
   posts=json.loads((src/(str(tid)+'.json')).read_text())['posts']
   sub={str(j):{f:r[f]for f in ['pid','post_time','content']}for j,r in enumerate(posts,1) if r['uid']==posts[index-1]['uid']}
   raw.write_text(json.dumps(sub,ensure_ascii=False,indent=1)+'\n')
  sub=json.loads(raw.read_text())
  assert list(sub)==[str(r[0])for r in places]
  for j,line in places:
   post=sub[str(j)];assert a[line].startswith(author+' 于 '+post['post_time'])
   links.append(dict(编号=k,署名=author,顺序=str(j),发文号=str(post['pid']),日期=post['post_time'],发文内容SHA256=sha(post['content'].encode()),类型='正文'if j==index else '同署关联',定位=f'https://github.com/lzjluzijie/beichao/blob/{REV}/content/beichao/{tid}.md#L{line}'))
  post=sub[str(index)];assert post['pid']==pid
  x=unpack(post['content']);assert x==a[lo:hi+1:2]
  if k=='S0976':
   assert x[0].count('如下的的自我')==1 and not re.search('<(?:i|em|span)\\b',post['content'])
   assert 'wikiquote' in sub['20']['content'] and '多改点细节' in sub['22']['content']
  else:assert '<i class="pstatus">'in post['content']and '04:23'in post['content']
  old=('\n\n'.join(x)+'\n').encode()
  z=[]
  for i,t in enumerate(x):
   y=b[mirror+2*i]
   assert ''.join(t.split())==''.join(y.split()),(k,i,t[:18],y[:18])
   u=t.replace('如下的的自我','如下的自我')
   z.append(u)
   allrows.append(dict(编号=k,段=str(i+1),北朝行=str(lo+2*i),镜像行=str(mirror+2*i),原段SHA256=sha(t.encode()),镜像段SHA256=sha(y.encode()),选段SHA256=sha(u.encode()),两版='字节一致' if y==t else '仅空白差异',处理='如下的的自我→如下的自我，连写重字去一' if u!=t else '原字照录'))
  val=('\n\n'.join(z)+'\n').encode()
  if make:
   for t,h in [('00 存本.txt',old),('02 整理正文.txt',val),('分章/001.txt',val)]: (d/t).write_bytes(h)
   print(k,len(x),len(''.join(val.decode().split())),len(norm(val.decode())),sha(val))
  else:
   f=c/'text'/k
   assert old==(d/'00 存本.txt').read_bytes()
   assert val==(f/'manuscript.txt').read_bytes()==(f/'chapters/001.txt').read_bytes()
   assert sha(val)==next(r['存本SHA256']for r in rows(c/'ready.csv') if r['编号']==k)
   assert sha(old)==next(r['基线SHA256']for r in rows(c/'editions-501.csv')if r['编号']==k)
 for name,data in [('reply-lines',allrows),('reply-posts',links)]:
  f=target/(name+'-501.csv')
  if make:write(f,data)
  else:assert data==rows(f)
 print('501 两帖14段、同署九处发文与镜像行号核合')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]),'--make'in sys.argv)
