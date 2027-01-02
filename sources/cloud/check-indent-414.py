"""离线复核。参数为补遗根、存本根。可选第三参数为本次试排目录。"""
import csv,hashlib,re,sys,json
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
def sha(x):return hashlib.sha256(x.encode()if isinstance(x,str)else x).hexdigest()
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def size(s):return len(''.join(s.split()))
def build(p,v,stage=None,save=False):
 c=p/'sources/cloud';base=v/'cloud/011/2599';d=stage or v/'cloud/414/2599'
 a=(base/'02 整理正文.txt').read_text()
 assert sha(a)=='bbb792073cb1891994137dc621ffa5385f31394eea8a3200553aaab198c7a59e'
 assert a.replace('      1637年的月','\n\n1637年的月')==(v/'cloud/058/2599/候校稿.txt').read_text()
 def check(f,t):
  if save and stage:f.write_bytes(t.encode())
  assert f.read_bytes()==t.encode()
 posts=rows(c/'zoo-posts-379.csv')
 chapters=[r for r in rows(c/'chapters-011.csv')if r['编号']=='2599']
 assert len(posts)==20 and len(chapters)==11
 lines=a.splitlines();new=list(lines);ed=[];rollback=[];ch=[];parts=[]
 for i,l in enumerate(lines,1):
  runs=list(re.finditer(' {2,}',l))
  if not runs:continue
  record,=[r for r in posts if int(r['选本起行'])<=i<=int(r['选本止行'])]
  src=int(record['北朝分帖序'])
  raw=(base/f'北朝原楼/{src:03}.txt').read_text()
  for m in runs:
   x,y=m.span()
   match=[(j,t) for j,q in enumerate(raw.splitlines(),1)for t in re.finditer('[ \xa0]{2,}',q) if q[t.end():t.end()+6].strip('“”')==l[y:y+6].strip('“”') and q[t.start()-5:t.start()].strip('“”')==l[x-5:x].strip('“”')]
   (j,t),=match
   why={(177,63):'两个物种名之间，原样保留',(297,118):'两个报价数字之间，原样保留'}.get((i,x+1),'')
   if not why:
    assert l[x-1] in '。”'
    why='分段，前次058已试排' if i==257 else '分段，编辑判断'
    rollback.append((i,x,y))
   ed.append(dict(编号='2599',原选行=i,原起位=x+1,原空格数=y-x,发文号=record['发文号'],北朝分帖序=src,原楼文件行=j,原楼起位=t.start()+1,原楼空位数=len(t[0]),处理=why,原选行SHA256=sha(l),原楼文件SHA256=sha(raw),出处=record['来源']))
 assert len(ed)==20 and len(rollback)==18
 for i,x,y in reversed(rollback):new[i-1]=new[i-1][:x]+'\n\n'+new[i-1][y:]
 for r in chapters:
  i=int(r['顺序']);u=int(r['起行'])-1;b=int(r['止行'])
  seg='\n'.join(new[u:b])+'\n'
  orig=(base/f'分章/{i:03}.txt').read_text()
  assert orig=='\n'.join(lines[u:b])+'\n' and sha(orig)==r['整理SHA256']
  assert ''.join(seg.split())==''.join(orig.split())
  check(d/f'试排分章/{i:03}.txt',seg)
  start=sum(x.count('\n')+1 for x in new[:u])+1;end=start+len(seg.splitlines())-1
  ch.append(dict(编号='2599',顺序=i,题名=r['题名'],原起行=u+1,原止行=b,试排起行=start,试排止行=end,分段处数=seg.count('\n')//2-orig.count('\n')//2,非空白字符=size(seg),原稿SHA256=sha(orig),试排SHA256=sha(seg)))
  parts.append(seg)
 out='\n'.join(parts)
 assert out=='\n'.join(new)+'\n' and sum(q['分段处数']for q in ch)==18 and len(out.splitlines())==527
 check(d/'候校稿.txt',out)
 for i,x,y in rollback:
  assert new[i-1][x:x+2]=='\n\n'
  new[i-1]=new[i-1][:x]+' '*(y-x)+new[i-1][x+2:]
 assert '\n'.join(new)+'\n'==a
 print(len(ed),len(ch),size(out),sha(out),[(i,l[:7]) for i,l in enumerate(out.splitlines(),1)if '1637年'in l])
 import unicodedata
 pages=json.loads((d/'分页.json').read_text())
 assert len(pages)==8 and sum(x[0] for x in pages)==239
 result=[];refs=[];saved={r['发文号']:r for r in posts}
 for i,(count,vals,h) in enumerate(pages,1):
  b=(d/'查档'/('0.json' if i==1 else f'page{i}.json')).read_bytes()
  r=json.loads(b);cap=r['archived_snapshots']['closest'];url=cap['url'].replace('http://web.archive.org','https://web.archive.org')
  assert cap['available'] and cap['status']=='200' and f'thread-762399-{i}-3.html'in url
  result.append(dict(编号='2599',查档日期='2027-01-02',网址=r['url'],性质=f'原帖第{i}页',结果='已回读',查档记录SHA256=sha(b),回放=url,网页SHA256=h,发文数=count))
  for pid in vals:
   z=(d/'发文原段'/(pid+'.txt')).read_text()
   t=''.join(x for x in unicodedata.normalize('NFKC',z)if x.isalnum())
   if pid in saved:assert sha(t)==saved[pid]['北朝归一SHA256']
   if pid in ('12026898','12027948','12027965'):assert '1637年的月' in z
   refs.append(dict(编号='2599',页=i,发文号=pid,序=saved[pid]['北朝分帖序']if pid in saved else '转引',缺月='原缺'if '1637年的月'in z else '',原段SHA256=sha(z),归一SHA256=sha(t),来源=url+'#pid'+pid))
 assert len(refs)==22 and set(saved)=={r['发文号']for r in refs if r['序']!='转引'}
 for i in (1,2,3):
  b=(d/f'查档/{i}.json').read_bytes();o=json.loads(b)
  assert o['archived_snapshots']=={}
  result.append(dict(编号='2599',查档日期='2027-01-02',网址=o['url'],性质=['','作者筛选推查','定位原发推查','历史域名作者筛选推查'][i],结果='未返回快照',查档记录SHA256=sha(b),回放='',网页SHA256='',发文数=''))
 return ed,ch,result,refs
if __name__=='__main__':
 for n,rs in zip(('indent','indent-parts','indent-archives','indent-posts'),build(*map(Path,sys.argv[1:]))):
  assert rows(Path(__file__).with_name(n+'-414.csv'))==[dict(zip(x,map(str,x.values())))for x in rs]
