"""参数为公库、私库和北朝镜像。旧题录按原帖号而非题名匹配。"""
from pathlib import Path
import csv,hashlib,re,json,sys,subprocess
if not __debug__:raise SystemExit('请启用断言')
p,v,b=map(Path,sys.argv[1:]);c=p/'sources/cloud'
D=Path(__file__).resolve().parent
make=__name__=='__assemble__'
def rows(path):return list(csv.DictReader(path.open(encoding='utf-8-sig')))
def sha(x):return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()
def verify(n,vals):
 path=D/(n+'-437.csv')
 if make:
  with path.open('w',encoding='utf-8-sig',newline='')as f:
   wr=csv.DictWriter(f,list(vals[0]),lineterminator='\n');wr.writeheader();wr.writerows(vals)
 assert rows(path)==vals
 print(n,len(vals))
bp='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def north(n):return ['']+subprocess.check_output(['git','-C',b,'show',bp+':content/beichao/'+str(n)+'.md']).decode().splitlines()
def src(n,i):return f'https://github.com/lzjluzijie/beichao/blob/{bp}/content/beichao/{n}.md#L{i}'
nl=north(613300)
file=v/'library/临高启明同人底稿总集/核对/待核.csv'
extras=[];who={}
for j,r in enumerate(rows(file),2):
 url=r['地址']
 if 'tieba.baidu.com/'not in url:continue
 tid=url.split('/')[-1];assert tid.isdigit()
 where=[i for i,t in enumerate(nl)if '/p/'+tid in t]
 assert where,(j,tid)
 acct=[i for i in where if '主题作者:'in nl[i]]
 i=acct[0]if acct else where[0];a=re.search(r'主题作者:\s*(\S+)',nl[i])[1]if acct else ''
 who[j]=a;key='TB'+tid
 note={113:'S0844同一原帖，维持E',133:'S0945转载，原号为六份报告，G',127:'2484第二节同题同日，待比转载文',128:'2484第一节同题，待比转载文',110:'同署2061，不能认作拍卖续章',135:'同署2061，仍须核体裁',123:'同题材2927，未据近题认同稿',122:'近题2368，另查首篇'}.get(j,'独立故事和归属待查')
 if j in (130,133,137):note+='。主题账号只作转帖人'
 extras.append(dict(线索定位=key,旧表行=str(j),题名=r['题名'],历史署名=r['署名或账号']or'待核',目录主题账号=a if a and a!='----' else '待核',来源平台='百度贴吧',原始链接=url,已知章节='未明',完结='未明',处理='按原帖号核北朝汇集帖'+('并查存档' if j in (107,110,127,128,134,135)else ''),障碍='未核得本帖全文',下一步='查作者单发及转载正文，核对开头、结尾和署名',判别=note,北朝行号='、'.join(map(str,where)),目录定位=src(613300,i),目录行SHA256=sha(nl[i])))
assert len(extras)==33 and sum(bool(a)for a in who.values())==13 and list(who.values()).count('----')==2
assert who[110]==who[135]=='一炮击沉' and who[113]=='三俗皇帝' and who[133]=='kangzhan5'
verify('topic',extras)
record=[]
for i,(k,tid)in enumerate(zip(['2061','2061','2131','2800','2181','2181','2419','2822','线索','线索','2484','2484'],'3822485933 4236090446 2219343875 3490049547 3866338626 3870345556 2271962400 4259582176 4133603260 3950066427 2767605066 2760492031'.split(),strict=True)):
 raw=((D if make else v/'cloud/437')/'records'/f'{i}.json').read_bytes()
 r=json.loads(raw);u=r['u'];a=r['response']
 assert r['k']==k and a['url']==u=='https://tieba.baidu.com/p/'+tid and a['archived_snapshots']=={} and a['timestamp']=='20261231'
 where=[j for j,x in enumerate(nl)if '/p/'+tid in x]
 assert where
 record.append(dict(编号=k if k!='线索'else 'TB'+tid,查询号=str(i),查档地址=u,查询时间=r['time'],目标日期=a['timestamp'],结果='未返回快照',回执SHA256=sha(raw),北朝位置=src(613300,where[-1]),位置行SHA256=sha(nl[where[-1]])))
verify('receipts',record)
links=[]
for k,n,i,tgt,note in [('2484',521931,16,'白露号','首发段内船名'),('2484',521931,264,'2013-12-18','作者发文日期对转载题注'),('2484',521931,270,'《伊王岛》','第二节原题'),('2484',521931,690,'鱼贯而出','选本止处'),('2484',521931,702,'我会修改','回应读者，不是续篇'),('2822',628972,4,'政治保卫总局的谈话','同名第二篇'),('2419',120764,4,'记文德嗣在济州','转载，部分'),('2131',111799,44,'完整','第五弹只放节选'),('2061',613300,110,'3414693556','原题为一百年后'),('2800',613300,1858,'第二章','不是第三章下'),('2181',613300,1966,'故事大纲','作者征求意见')]:
 t=north(n)[i]
 assert tgt in t,(k,i)
 links.append(dict(编号=k,原帖=str(n),行号=str(i),定位=tgt,依据=note,链接=src(n,i),行SHA256=sha(t)))
verify('topic-lines',links)
