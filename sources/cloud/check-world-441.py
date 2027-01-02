"""python3 check-world-441.py 公库 私档 只读原库 北朝存库"""
from pathlib import Path
import sys,csv,hashlib,subprocess,json,re,io
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def table(h,a):
 t=io.StringIO();w=csv.writer(t,lineterminator='\n');w.writerow(h.split());w.writerows(a);return t.getvalue().encode('utf-8-sig')
def build(p,v,o,n,d,save=False):
 def check(name,b):
  f=d/name
  if save:f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
  assert f.read_bytes()==b,name
 def git(root,rev,path):return subprocess.check_output(['git','-C',root,'show',rev+':'+path])
 w='a4f7b3385a6ddd115abd1633f8e205a67c60076f';z='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
 g='广州大世界2';j='兼填帝国长女团歌一首'
 paths={s:'data/wikitext/'+s+'.txt' for s in (g,j)}
 paths.update({s:f'content/beichao/{s}.md' for s in ['613300','652460','580607']})
 pages={s:git(o,w,f) if s in [g,j]else git(n,z,f)for s,f in paths.items()}
 def url(s,i):return 'https://github.com/lzjluzijie/'+('lgqm/blob/'+w if s in (g,j)else'beichao/blob/'+z)+'/'+paths[s]+'#L'+str(i)
 a=[]
 for k,x,hits in [('2368',g,{4:'斯通尼屠夫',10:'2941089183',15:'未完结',17:'2014-03-24',19:'2014-03-27'}),('2368','613300',{670:'2679724966',1402:'2941089183',1552:'斯通尼屠夫'}),('2368','652460',{786:'斯通尼屠夫'}),('2927',j,{7:'红茶提督',8:'tid=39953',19:'2012-5-25',26:'完结'}),('2927','613300',{788:'1610940190'}),('N0059','613300',{602:'2877181230',1378:'2704517405'}),('N0059','580607',{52:'footjob76',54:'2800981400?pid=44140242410'}),('2484','613300',{1148:'2767605066',1150:'2760492031'})]:
  for i,q in hits.items():
   b=pages[x].splitlines(True)[i-1];assert q in b.decode(),(x,i)
   a.append([k,x,i,q,sha(b),url(x,i)])
 check('world-map-441.csv',table('关联号 来源 行 定位词 行SHA256 链接',a))
 records=[]
 for i,num in enumerate('2767605066 2760492031 2679724966 1610940190 2704517405 2767605066 2760492031 2941089183 2877181230 2800981400'.split()):
  b=(d/'records'/f'{i}.json').read_bytes();x=json.loads(b);r=x['response']
  assert num in x['u']==r['url']and r['archived_snapshots']=={} and r['timestamp']=='20261231'
  records.append([x['k'],i,x['u'],x['time'],r['timestamp'],'未返回快照',sha(b)])
 check('receipts-441.csv',table('关联号 查询号 查询网址 查询时间 目标日期 结果 回执SHA256',records))
 old=v/'cloud/027/2368';assert pages[g]==(old/'对照/旧页.txt').read_bytes()
 l=pages[g].splitlines(True);y=[];t=b''
 for m,(i,jj,title,sz)in enumerate([(25,57,'田御史赴任途中',2864),(59,83,'广州大世界的筹建与回顾',2232),(85,97,'招工与地下市场',1577)],1):
  part=b''.join(l[i-1:jj]);b=part+(b'\n' if m<3 else b'')
  assert len(''.join(b.decode().split()))==sz
  if m==2:assert part==(old/'02 整理正文.txt').read_bytes()
  y.append(['2368',m,title,i,jj,sz,sha(part),sha(b),url(g,i)+'-L'+str(jj)])
  check(f'连载/2368/分章/{m:03}.txt',b);t+=b
 s=t.decode();r=[x for x in s.splitlines()if x]
 assert t==b''.join(l[24:97])and len(r)==len(set(r))==37 and not re.search(r'[*＊□�■]',s)
 assert s.count('“')==s.count('”')==13 and all(x.count('“')==x.count('”')for x in r)
 y.append(['2368',0,'现存全段，未完',25,97,6673,sha(t),sha(t),url(g,25)+'-L97'])
 check('world-parts-441.csv',table('编号 分件 编辑说明题 旧页起 旧页止 非空白字符 原区间SHA256 含件间空行SHA256 来源',y))
 check('连载/2368/02 整理正文.txt',t)
 check('连载/2368/目录.csv',(d/'world-parts-441.csv').read_bytes())
 check('连载/2368/来源与校记.md',('第027批2368对照/旧页.txt 原页SHA256 '+sha(pages[g])+'。旧页未完，取25至97行全部37段，标题仅入目录，前两件各保留件末空行。保留原字，包括“自厚牧”“流通劵”。现存末段止于地下市场形成。原选本59至83行字节未改。\n').encode())
 if not save:
  for name in ['world-map-441.csv','world-parts-441.csv','receipts-441.csv']:assert (p/'sources/cloud'/name).read_bytes()==(d/name).read_bytes()
 print('441 核合20处原位、10次查档与2368全部三件37段6673字，保留027选本')
if __name__=='__main__':
 p,v,o,n=map(Path,sys.argv[1:]);build(p,v,o,n,v/'cloud/441')
