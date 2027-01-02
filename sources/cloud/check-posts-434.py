"""第434批。参数为公库、私库、原书库、北朝镜像。仅离线读取历史提交。"""
import csv,io,re,sys,subprocess,hashlib,json
from pathlib import Path
from collections import Counter
from urllib.parse import unquote
if not __debug__:raise SystemExit('请启用断言')
D=Path(__file__).resolve().parent
p,v,w,b=map(Path,sys.argv[1:])
make=__name__=='__assemble__'
def get(repo,ref,f):return subprocess.check_output(['git','-C',repo,'show',ref+':'+f])
def rows(path):return list(csv.DictReader(io.StringIO(get(p,'6a65022c4a01498e3a27304b846449f8e4a75ede',path).decode('utf-8-sig'))))
def sha(x):return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()
def verify(n,vals):
 path=D/(n+'-434.csv')
 if make:
  with path.open('w',encoding='utf-8-sig',newline='')as f:
   wr=csv.DictWriter(f,list(vals[0]),lineterminator='\n');wr.writeheader();wr.writerows(vals)
 assert list(csv.DictReader(path.open(encoding='utf-8-sig')))==vals
 print(n,len(vals))
cc={r['编号']:r for r in rows('sources/cloud/catalog.csv')}
wp='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
bp='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def north(n):return get(b,bp,'content/beichao/'+n+'.md').decode().splitlines()
nl=north('613300')
pages={}
posts=[]
for ix,r in enumerate(rows('sources/parts.csv'),2):
 if r['来源组']!='贴吧':continue
 k=r['编号'];a=cc.get(k,{});src=a.get('来源','');loc=r['定位']
 m=re.search(r'tieba.baidu.com/p/(\d+)',loc)
 tid=m[1]if m else ''
 if k not in pages:
  pages[k]=get(w,wp,'data/wikitext/'+unquote(src.split('/data/wikitext/')[1].split('#')[0])).decode().splitlines() if '/data/wikitext/'in src else []
 lines=pages[k];northlines=[str(i)for i,t in enumerate(nl,1)if tid and '/p/'+tid in t]
 refs=[str(i)for i,t in enumerate(lines,1)if tid and tid in t]
 kind='非数字帖址'if not tid else '选本来源非旧页' if not lines else '旧页已列' if refs else '旧页未列，已注' if tid in a['复核说明'] else '旧页及复核说明未列'
 posts.append(dict(编号=k,作品=r['作品'],早期分帖表行=str(ix),题名=r['题名'],分帖序=r['序号'],定位=loc,贴吧号=tid,北朝613300行='、'.join(northlines),旧页行='、'.join(refs),第433批判别=kind))
verify('post-map',posts);print(Counter(r['第433批判别']for r in posts))
assert len(posts)==191
extra=[]
for j,k in enumerate(['2086','2080','2080','2507','2282','2282','2086','2507','2080','2669','2669','2080','2669','2080','2669']):
 raw=((D if make else v/'cloud/434')/'records'/f'{j}.json').read_bytes()
 r=json.loads(raw);u=r['u'];a=r['response']
 assert r['k']==k and a['url']==u and a['archived_snapshots']=={} and a['timestamp']=='20261231'
 extra.append(dict(编号=k,查询号=str(j),查档地址=u,查询时间=r['time'],目标日期=a['timestamp'],结果='未返回快照',回执SHA256=sha(raw)))
verify('receipts',extra)
marks=[]
def cite(k,what,ls,i,s,desc,url):
 t=ls[i-1];assert s in t,(what,i)
 marks.append(dict(编号=k,对照=what,行号=str(i),定位=s,依据=desc,行SHA256=sha(t),链接=url+'#L'+str(i)))
for k,li,tid in [('2080',1564,'4372772611'),('2080',1906,'4394513614'),('2080',1566,'4399934968'),('2669',1554,'4105734368'),('2669',1562,'4108975072')]:
 x,=[u for u in posts if u['编号']==k and u['贴吧号']==tid]
 assert x['北朝613300行']==str(li) and '主题作者: zltts1' in nl[li-1]
 cite(k,'北朝汇集帖',nl,li,tid,x['题名'],'https://github.com/lzjluzijie/beichao/blob/'+bp+'/content/beichao/613300.md')
for k,i,s,desc in [('2080',11,'4372772611','旧页首帖'),('2080',12,'4394513614','旧页第二帖'),('2080',170,'把坑挖深点','作者附言'),('2669',11,'4108975072','仅480'),('2282',14,'3596849','之二'),('2282',15,'3597073','构思'),('2282',106,'黎人歌','另篇指引'),('2909',40,'3633088','作者题注为后续'),('2909',56,'在黎区的路上','回指前作'),('2086',9,'3666941','南朝原题'),('2086',14,'完结','标记'),('2086',30,'巨头部分暂缺','缺段声明'),('2507',8,'41876','原题称补完'),('2507',26,'未完结','状态'),('2507',87,'中间缺','缺段说明'),('2507',91,'平述情节','改述声明'),('2507',93,'从头开始','从头重说'),('2507',115,'前文','回指第一章')]:
 url=cc[k]['来源'].split('#')[0]
 lines=get(w,wp,'data/wikitext/'+unquote(url.split('/data/wikitext/')[1])).decode().splitlines()
 cite(k,'原库旧页',lines,i,s,desc,url)
verify('post-evidence',marks)
