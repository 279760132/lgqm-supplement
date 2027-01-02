"""python3 check-posts-453.py 公库 私库 北朝 另排本"""
from pathlib import Path
import io,re,sys,hashlib,csv,json,subprocess,html
if not __debug__:raise SystemExit('需要启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def clean(s):return ''.join(s.split())
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
rev='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
alt='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def build(p,v,n,m,d,make=False):
 def table(f,head,vals):
  s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(head.split());w.writerows(vals)
  b=s.getvalue().encode('utf-8-sig');fn=f+'-453.csv'
  if make:(d/fn).write_bytes(b)
  else:assert (p/'sources/cloud'/fn).read_bytes()==(d/fn).read_bytes()==b
 def lines(k,mirror=False):
  return ['']+subprocess.check_output(['git','-C',m if mirror else n,'show',f'{alt}:content/9025/{k}.md' if mirror else f'{rev}:content/beichao/{k}.md']).decode().splitlines()
 def url(k,a,b):return f'https://github.com/lzjluzijie/beichao/blob/{rev}/content/beichao/{k}.md#L{a}-L{b}'
 ids=['S0670']*6+['2290']*3+['2139']*4+['S0093']*3+['S0717']+['S0693']*5
 rr=[];urls=[]
 for i,k in enumerate(ids):
  b=(d/f'records/{i}.json').read_bytes();x=json.loads(b);z=x['response'];u=x['u']
  assert k==x['k']and u==z['url']and z['timestamp']=='20261231'and z['archived_snapshots']=={}
  rr.append([k,i,u,x['time'],z['timestamp'],'本次未返回快照',sha(b)]);urls.append(u)
 assert len(set(urls))==22
 table('receipts','编号 查询号 查询网址 查询时间 目标日期 结果 回执SHA256',rr)
 queries=json.loads((d/'queries.json').read_bytes());assert len(queries)==22
 report=[]
 for k,q,count,ext in queries:
  keys=sorted({u.split('/')[-1][:-3] for u in ext if u.startswith(('https://github.com/lzjluzijie/beichao/','https://github.com/lzjluzijie/lgqm-sjk/'))})
  assert 0<=len(ext)<=count<=25
  report.append([k,q,count,len(ext),'、'.join(keys),'上限25条，单号命中不作正文依据' if count==25 else '仅据核实的同题文件追查'])
 table('search','编号 GitHub检索式 返回条数 项目外条数 北朝和另排本主题 说明',report)
 parts=[(i,r)for i,r in enumerate(read(p/'sources/parts.csv'),2)if r['编号']in ('S0093','S0717','S0693')]
 assert len(parts)==11
 out=[]
 for i,r in parts:
  k=r['编号'];j=int(r['序号']);u=r['定位'];num={'S0093':13+j,'S0717':16,'S0693':16+j}[k]
  if k=='S0093':assert u.split('-')[1]==urls[num].split('tid=')[1]and 'AI'in r['题名']
  if k=='S0693':assert u.replace('https:', 'http:')==urls[num]
  if k=='S0717':assert '/topic/61'in u and '/topic/61'in urls[num]
  out.append([k,i,j,r['题名'],u,num,'保留AI标识'if k=='S0093' else '题录待取'])
 table('entry','编号 分帖表行 原序 题录 定位 查询号 记录',out)
 def post(k,pid):
  x=json.loads((d/f'对照/{k}.json').read_bytes())
  assert x['tid']==k
  z,=[j for j in x['posts']if j['pid']==pid]
  return z
 out=[]
 for key,k,pid,j,word,desc in [
 ('S0670',744251,11380604,44,'5601351265','前帖作者引贴吧'),
 ('S0670',744251,11392064,100,'他叫陆五','前帖陆五跟踪'),
 ('S0670',744251,11405027,156,'744847','作者转指梧州篇'),
 ('S0670',750272,11577322,18,'5614157341','求书帖读者回复'),
 ('S0670',750272,11577754,40,'作者在此','作者确认身份'),
 ('S0670',750272,11578421,56,'744847','同一作者回链北朝'),
 ('S0670',752271,11644055,154,'5614157341','尚羽人物设定下作者标修改版'),
 ('S0670',744847,11405041,146,'熊文灿干笑','熊文灿会面在梧州篇'),
 ('2080',613300,8211017,1566,'4399934968','五改至七题录'),
 ('2080',652460,8601010,1608,'东方见闻录','第501条节选题录'),
 ('2139',723350,10778568,310,'序章已经更完','序章及断更说明'),
 ('S0760',753128,11694696,264,'反澳势力的反扑','票数不证明有续稿'),
 ('S0693',613300,7530478,122,'再度增添的力量','第六章属别作')]+[('S0693',613300,7530478,j,urls[17+i].split('/')[-1],f'第{i+1}帖') for i,j in enumerate([330,334,336,340,338])]:
  a=lines(k);z=post(k,pid);assert word in z['content']and word in a[j],(k,pid,j)
  if key=='S0670'and pid!=11577322:assert z['uid']==111754
  if pid==11644055:assert '修改版' in a[j]
  out.append([key,k,pid,z['uid'],z['post_time'],j,desc,sha(a[j].encode()),url(k,j,j)])
 table('route','编号 主题号 发文号 作者号 时间 北朝行 核对事项 行SHA256 来源',out)
 k=713159;a=lines(k);y=lines(k,True);out=[]
 for i,(l,r,pid) in enumerate([(14,38,10390022),(110,166,10390631),(370,402,10406815)],1):
  z=post(k,pid);assert z['uid']==108133
  x=clean(''.join(a[l:r+1]));s=(v/f'cloud/035/S0760/分章/{i:03d}.txt').read_bytes()
  m0=[14,106,348][i-1];m1=m0+(r-l)
  assert clean(s.decode())==x==clean(''.join(y[m0:m1+1])),i
  assert clean(html.unescape(re.sub('<[^>]*>','',z['content']))).endswith(x)
  out.append(['S0760',i,pid,l,r,len(x),sha(s),sha(x.encode()),url(k,l,r),m0,m1,f'https://github.com/lzjluzijie/lgqm-sjk/blob/{alt}/content/9025/713159.md#L{m0}-L{m1}'])
 table('blood','编号 原序 发文号 起行 止行 非空白字符 分件SHA256 去空白SHA256 来源 另排起行 另排止行 另排本',out)
 assert sum(t[5] for t in out)==10151
 print('453 核合22次查档、22组检索、11个分帖位置、18处跨帖定位、血色三件')
if __name__=='__main__':
 p,v,n,m=map(Path,sys.argv[1:]);build(p,v,n,m,v/'cloud/453')
