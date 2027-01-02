"""python3 check-routes-461.py 补遗库 私存库 北朝备份"""
from pathlib import Path
import io,re,sys,hashlib,csv,json,subprocess
if not __debug__:raise SystemExit('需启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def build(p,v,n,d,make=False):
 c=p/'sources/cloud'
 def table(f,h,vals):
  s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(vals)
  b=s.getvalue().encode('utf-8-sig');fn=f+'-461.csv'
  if make:(d/fn).write_bytes(b)
  else:assert (c/fn).read_bytes()==(d/fn).read_bytes()==b
 def get(t):return ['']+subprocess.check_output(['git','-C',n,'show',nr+':content/beichao/'+str(t)+'.md']).decode().splitlines()
 def loc(t,i):return f'https://github.com/lzjluzijie/beichao/blob/{nr}/content/beichao/{t}.md#L{i}'
 def flat(s):return ''.join(s.split())
 catalog={r['编号']:r for r in read(c/'catalog.csv')}
 rr=[];urls=[]
 for i in range(16):
  b=(d/f'records/{i}.json').read_bytes();q=json.loads(b);z=q['response'];u=q['u']
  assert u==z['url']and z['timestamp']=='20261231' and z['archived_snapshots']=={}
  rr.append([q['k'],i,u,q['time'],z['timestamp'],'本次未返回快照',sha(b)]);urls.append(u)
 assert len(set(urls))==16
 table('receipts','编号 查询号 查询网址 查询时间 目标日期 结果 回执SHA256',rr)
 queries=json.loads((d/'queries.json').read_bytes());assert len(queries)==15
 assert set(u.rsplit('/',1)[1]for *_,ext in queries for u in ext)=={'613300.md','33411.md','033411.md','652460.md','678416.md'}
 table('search','编号 GitHub检索式 返回条数 项目外条数 项目外文件 限定说明',[[k,q,count,len(ext),'、'.join(u.rsplit('/',1)[1]for u in ext),'返回上限25条'if count==25 else '仅按返回记录判断']for k,q,count,ext in queries])
 nb=get(613300);t={r['编号']:r for r in read(c/'tieba-003.csv')};rs=[]
 for i,ln in enumerate([[64,1578],[154,1648],[216],[274],[362],[1204],[1390],[1954],[2028]],3):
  k=rr[i][0];a=t[k]
  assert urls[i]==a['原帖'].replace('https:','http:') and [loc(613300,j)for j in ln]==[u for u in [a['目录定位'],a['第二处定位']]if u]
  assert all(urls[i]in nb[j]for j in ln) and (not a['后表主题账号'] or a['后表主题账号'] in nb[ln[-1]])
  rs.append([k,a['作品'],catalog[k]['署名'],a['原帖'],a['目录定位'],a['第二处定位'],a['后表主题账号'],i,'仍缺原帖正文'])
 table('entry','编号 作品 署名 原帖 目录定位 第二处定位 后表主题账号 查询号 结论',rs)
 assert urls[12]in get(543288)[8072] and urls[13]==urls[12].replace('http:','https:') and urls[12]==urls[4]+'?pn=2'
 other=get(652460)
 assert '4184036706'in nb[2026]and 'hjgjg09'in nb[2026]and '黑尔好运'in other[1952]and '黑尔回归旧世界'in nb[2028]
 book=v/'cloud/013/2130'
 assert urls[14]in (book/'来源/旧页.txt').read_text().splitlines()[10]and '4184036706'in urls[14]
 z=(book/'02 整理正文.txt').read_bytes();assert sha(z)==catalog['2130']['存本SHA256']and (book/'分章/001.txt').read_bytes()==z
 assert urls[15]in get(678416)[60] and '33411'in urls[15] and '平氏还乡团'in other[1482]
 links=[]
 for k,t0,i,w,u in [('S0684',543288,8072,'3697039630','第二页链接'),('S0695',678416,60,'33411','前传合辑入口'),('2360',652460,1482,'平氏还乡团','灰机合辑目录'),('2130',652460,1952,'黑尔好运','第一篇灰机目录'),('2130',613300,2026,'4184036706','第一篇贴吧目录'),('S0714',613300,2028,'4184780739','第二篇贴吧目录')]:
  x=get(t0)[i];assert w in x
  links.append([k,u,w,sha(x.encode()),loc(t0,i)])
 table('routes','编号 关系 核对词 原行SHA256 位置',links)
 a=get(33411);assert '平成球圣'in a[10]
 x=flat(''.join(a[12:33])).replace('**','');x=x[x.index('平家还乡团'):]
 base=v/'cloud/413/2360';joined=b'';parts=[];off=0
 for j,r in enumerate(read(base/'目录.csv'),1):
  z=(base/f'分章/{j:03}.txt').read_bytes();joined+=z
  assert sha(z)==r['SHA256']
  y=flat(z.decode());assert y.startswith(r['分件名']) or j==4
  u=y if j<4 else y.replace('前传·东南亚篇·南国山河','前传·东南亚篇南国山河',1)
  assert x[off:off+len(u)]==u
  parts.append(['2360',j,r['分件名'],off+1,off+len(u),len(y),sha(z),sha(u.encode()),'题内多一间隔号'if j==4 else '去空白同文',loc(33411,12)])
  off+=len(u)
 assert len(parts)==4 and off==len(x)==10167 and joined==(base/'02 整理正文.txt').read_bytes()and sha(joined)==catalog['2360']['存本SHA256']
 table('islands','编号 分件 题名 北朝起位 北朝止位 选本字符 分件SHA256 对读SHA256 区别 首帖',parts)
 gaps=[]
 for k,j,i,no,pid,missing in [('S0215',3,107,0,'532599062','7至29'),('S0228',4,187,1,'532603703','189至211')]:
  folder=v/'cloud/043'/k;data=(folder/'02 整理正文.txt').read_bytes();rows=read(folder/'目录.csv')
  assert len(rows)==8 and data==b''.join((folder/f'分章/{l:03}.txt').read_bytes()for l in range(1,9)) and sha(data)==catalog[k]['存本SHA256']
  part=(folder/f'分章/{j:03}.txt').read_bytes();r=rows[j-1];assert sha(part)==r['SHA256'] and pid in r['来源']and pid in urls[no]
  h=i-int(r['起行'])+1
  for at in (0,2):
   ln=data.decode().splitlines()[i+at-1];assert ln==part.decode().splitlines()[h+at-1] and ln
   gaps.append([k,j,pid,missing,'缺前'if not at else'缺后',i+at,h+at,sha(ln.encode()),r['来源']])
 table('gaps','编号 件序 固定发文 原楼缺行 界面 合稿行 分件行 边界行SHA256 来源',gaps)
 print('461 核九帖、16次查档、15组检索、两处缺段、平氏四件与纸老虎前篇')
if __name__=='__main__':
 p,v,n=map(Path,sys.argv[1:]);build(p,v,n,v/'cloud/461')
