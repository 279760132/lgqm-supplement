"""python3 check-editions-457.py 公库 私库 只读原库 北朝"""
from pathlib import Path
import io,re,sys,hashlib,csv,json,subprocess,runpy,os
if not __debug__:raise SystemExit('需要启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
rev='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def build(p,v,o,n,d,make=False):
 c=p/'sources/cloud'
 def table(f,h,vals):
  s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(vals)
  b=s.getvalue().encode('utf-8-sig');fn=f+'-457.csv'
  if make:(d/fn).write_bytes(b)
  else:assert (c/fn).read_bytes()==(d/fn).read_bytes()==b
 e=v/'cloud/161/S0465';f=v/'cloud/011/2153'
 x=json.loads((e/'原页.json').read_bytes());assert x['修订']==28079
 a=x['节点'];links=x['原发及互引']
 assert [w[1]for w in a.values()if w[0]=='h1'][:2]==['修订第二版','第一版']
 rr=[];urls=[]
 for i in range(34):
  b=(d/f'records/{i}.json').read_bytes();q=json.loads(b);z=q['response'];u=q['u']
  assert u==z['url']and z['timestamp']=='20261231'and z['archived_snapshots']=={}
  rr.append([q['k'],i,u,q['time'],z['timestamp'],'本次未返回快照',sha(b)]);urls.append(u)
 assert len(set(urls))==34
 assert urls[30:32]==[f'http://bbs.northernbbs.com/thread-{t}-1-1.html'for t in (34299,29444)]
 table('receipts','编号 查询号 查询网址 查询时间 目标日期 结果 回执SHA256',rr)
 queries=json.loads((d/'queries.json').read_bytes());assert len(queries)==17
 assert set(u.rsplit('/',1)[1]for *_,ext in queries for u in ext)=={'613300.md'}
 table('search','编号 GitHub检索式 返回条数 项目外条数 限定说明',[[k,q,count,len(ext),'返回上限25条'if count==25 else '仅按返回记录判断']for k,q,count,ext in queries])
 parts=[(i,r)for i,r in enumerate(read(p/'sources/parts.csv'),2)if r['编号']in ('S0056','S0249','S0338','S0406','S0452','S0617','S0686')]
 assert len(parts)==14
 nb=['']+subprocess.check_output(['git','-C',n,'show',nr+':content/beichao/613300.md']).decode().splitlines()
 out=[]
 for num,(i,r) in enumerate(parts,16):
  k=r['编号'];j=int(r['序号']);u=r['定位'];assert rr[num][0]==k
  if k!='S0686':assert u.split('-')[1]==urls[num].split('tid=')[1]
  else:
   assert u.replace('https:', 'http:')==urls[num]
   assert all(urls[num].split('/')[-1]in nb[l] for l in [168+2*j,1626+2*j])
  out.append([k,i,j,r['题名'],u,num,'目录，未取正文'])
 table('entry','编号 分帖表行 原序 题录 定位 查询号 记录',out)
 lib=runpy.run_path(str(c/'check-edition-161.py'))
 h,rs=lib['build'](e,f)
 for (name,fields),z in zip(h.items(),rs):
  assert list(csv.reader((c/(name+'-161.csv')).open(encoding='utf-8-sig')))==[fields]+[list(map(str,x))for x in z]
 parallel=lib['compare'](e,v);assert len(parallel)==18
 old=read(c/'old-parts-161.csv');assert [r['起行']for r in old[11:13]]==['913','919'] and all(str(t)not in a for t in (918,))
 assert old[11]['题名'].startswith('第十二节') and old[12]['题名'].startswith('十四节')
 rows=[]
 for j,(loc,row) in enumerate(zip(read(c/'positions-161.csv')[:17],read(c/'chapters-161.csv')),1):
  l=loc['旧页行'].split(',')[0];title=a[l][1];b=(e/f'分章/{j:03d}.txt').read_bytes()
  assert int(row['顺序'])==j and sha(b)==row['SHA256']
  if j<17:
   idx,t,u=links[j+1];assert title in t and u.endswith(urls[j-1])
  else:idx='';u='';assert title=='17. 降低成本'
  assert title.replace('“步枪','”步枪')==row['分件名']
  hits=parallel[j][3:];assert len(hits)==20
  rows.append(['S0465',j,row['分件名'],l,idx,urls[j-1]if j<17 else '',j-1 if j<17 else '',sha(b),parallel[j][1],parallel[j][2],'、'.join(old[t]['题名']for t,num in enumerate(hits)if num)])
 assert len(rows)==17 and rows[12][-2]==623 and not any(t[-2]for t in rows[-2:])
 table('chapters-map','编号 修订序 选本节名 原页行 专栏目录行 知乎原址 查询号 整理SHA256 归一字符 初版连续十五字覆盖并集 初版对应题',rows)
 cross=[]
 for j,i,w in [(39,113,'澳宋迫击炮小传'),(40,24,'熊二'),(40,46,'石城'),(50,52,'熊二'),(50,184,'方世玉')]:
  name=f'content/1008/{j:04}.md';data=subprocess.check_output(['git','-C',o,'show',rev+':'+name])
  lines=data.decode().splitlines();assert w in lines[i-1]
  m={39:0,40:773,50:774}[j]
  if m:
   assert str(j)+'.'+lines[3].split(': ',1)[1]in a[str(m)][1]
   assert any(at==m and u.endswith(urls[32+(m-773)]) for at,t,u in links)
  cross.append(['2153' if not m else 'S0465',m or '初版题名',j,i,w,sha(data),f'https://github.com/lzjluzijie/lgqm/blob/{rev}/{name}#L{i}'])
 table('cross','编号 对应存页行 抉择节次 行号 核对词 原书库文件SHA256 原位',cross)
 b=(f/'分章/008.txt').read_bytes();lines=b.decode().splitlines(True);s=lines[6]
 y=(e/'分章/005.txt').read_text().splitlines()[8]
 assert s[66:68]=='**' and y[103:106]=='拔出来' and s[51:66]==y[88:103]and s[68:72]==y[106:110]
 lines[6]=s[:66]+y[103:106]+s[68:];trial=''.join(lines).encode()
 lines[6]=lines[6][:66]+'**'+lines[6][69:];assert ''.join(lines).encode()==b
 g=d/'校样/初版第八节对读.txt'
 if make:g.parent.mkdir(exist_ok=True);g.write_bytes(trial)
 assert g.read_bytes()==trial
 table('trial','编号 初版原页行 初版分件行 初版列 原字 二版原页行 二版分件行 二版列 候选 原件SHA256 备校SHA256 处理',[['2153',889,7,'67至68','**',623,9,'104至106','拔出来',sha(b),sha(trial),'同署重写版旁证，未入正文']])
 print('457 复核34次查档、17项搜索、七部14帖、初版20件、修订17节和4附录、5个交叉位置及可逆校样')
if __name__=='__main__':
 p,v,o,n=map(Path,sys.argv[1:]);build(p,v,o,n,v/'cloud/457')
