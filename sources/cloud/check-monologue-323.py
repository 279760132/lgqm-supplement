"""从北朝两份存本复验程程独白，另查《秘密档案》的对应段。"""
import json,csv,re,html,hashlib,sys,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
commit='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
url='https://github.com/lzjluzijie/beichao/blob/'+commit+'/content/beichao/'
def sha(b):return hashlib.sha256(b).hexdigest()
def extract(t,n,h,c):
 assert t['tid']==408033 and t['author']==78069 and len(t['posts'])==690
 assert sum(z['uid']==78069 for z in t['posts'])==176
 a=[];b=[]
 for i,pid,uid,lo,hi,role in [(634,4460018,78069,11928,11948,'说明和定稿删段'),(635,4460079,68666,11952,11962,'大灰舰队贴原题链接'),(636,4460099,78069,11966,11978,'作者确认前帖所指'),(651,4489029,78069,12146,12164,'转载与擅自添字说明'),(666,4561754,78069,12318,12328,'新笔名和计划')]:
  z=t['posts'][i-1];x=z['content']
  assert z['pid']==pid and z['uid']==uid and z['post_time'] in n[lo-1]
  if uid==78069:assert n[lo-1].startswith('東羿墨 于 ')
  if i==634:
   lines=[html.unescape(q) for q in re.findall('<div align="left">(.*?)</div>',x,re.S)]
   desc=[html.unescape(v.strip())for v in x.split('</blockquote></div>')[1].split('<div align="left">')[0].split('<br>') if v.strip()]
   assert len(desc)==7 and '定稿' in desc[0] and '没放了' in desc[1]
   assert ''.join(desc+lines)==''.join(n[11935:11948])
   assert len(lines)==22 and '郑芝龙' in lines[0] and '邓芝龙' in lines[1]
   assert len(set(lines))==22 and sum(map(len,lines))==1510
   for j,line in enumerate(lines,1):
    b.append(['2118',pid,j,len(line),sha(line.encode()),'异写照录' if j==2 else '原段',url+'408033.md#L11948'])
  if i==635:assert 'tid=75066' in x
  if i==636:assert '我说的就是这篇' in x and '4460079'in x
  if i==651:assert '任意添加文字' in x
  if i==666:assert '新的筆名'in x and '程程'in x
  a.append(['2118',i,pid,uid,z['post_time'],role,sha(x.encode()),url+f'408033.md#L{lo}-L{hi}'])
 for k,fp in [('2118','838c5296ae75'),('2680','170dbb253b9e')]:
  d=(c/'text'/k/'manuscript.txt').read_bytes()
  assert sha(d).startswith(fp) and not any(q in d.decode() for q in lines if len(q)>20)
 z=d.decode().splitlines()[64]
 assert z in re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',h[273]) and '平庸'in z and '课题'in z
 return a,b,desc,lines
def check(c,v,bc):
 def source(k):
  return subprocess.check_output(['git','-C',bc,'show',commit+':content/beichao/'+k+'.md']).decode().splitlines()
 p=v/'cloud/323/2118'
 t=json.loads((p/'原帖.json').read_bytes())
 a,b,desc,lines=extract(t,source('408033'),source('75066'),c)
 for base,rows in [('monologue-posts',a),('monologue-lines',b)]:
  with (c/(base+'-323.csv')).open(encoding='utf-8-sig',newline='')as f:
   assert list(csv.reader(f))[1:]==[list(map(str,y))for y in rows]
 body='\n\n'.join(lines)+'\n'
 assert (p/'独白.txt').read_text()==body and (p/'作者说明.txt').read_text()=='\n\n'.join(desc)+'\n'
 assert (c/'monologue-323.md').read_text().split('## 原文\n\n')[1]==body
 assert all((p/f'分段/{i:02}.txt').read_text()==q+'\n' for i,q in enumerate(lines,1))
 print('程程独白22段1510字，发文五则，秘密档案第65行和北朝原帖相符')
if __name__=='__main__':check(*map(Path,sys.argv[1:4]))
