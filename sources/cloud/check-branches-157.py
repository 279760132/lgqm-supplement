"""离线核对 2309 双线转载题署、章节、差异与已有存本。"""
import argparse,csv,hashlib,html,io,json,re,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('必须开启断言')
HOME=Path(__file__).parent
PR='7373a7ee306d692d41492c5a0323ea218ff7a58f'
LR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
BR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
TITLE='澳宋---真实的历史，虚假的谎言'
SHORT='天外来客'
WHO='tangkai0080'
RAW='36f7b38cc18b19ddf02cb8aef2cd89152ad4efefbd66ce4f1483e064cdf7f0bb'
OLD='6a7d70b52d81491836f82fa9fea99a404c26bedceee6548c5322395705ec3e03'
STORED='80e25df01f263a7a13ad839590f56e523bdb149c1b50792fdc1811f42c9f2f6e'
FINAL='4a87ef7e3ffd7e4b1eca8771f22411484826263d9d0980f4afc6732393208911'
ALT='c6cf42db18526f949c0f5a732ec9f034ae5d909571265050c64abf9cb4337709'
PROOF='108272c90579c6c2fa4141e2eb1cfda4ad784f88e375be7ed417c91c37eeb25d'
def sha(b):return hashlib.sha256(b).hexdigest()
def clean(z):return html.unescape(re.sub('<[^>]*>','',z)).strip()
def raw(s):return ''.join(s.split())
def norm(x):return ''.join(c for c in x if c.isalnum())
def take(p,rev,f):return subprocess.check_output(['git','-C',p,'show',rev+':'+f])
def index(a):
 return {n:raw(s)for n,s in enumerate(a.decode().splitlines(),1)if s.strip()}
def hx(s):return sha(s.encode())
def genproof(src):
 b=(src/'idx877.tmp').read_bytes()
 assert sha(b)==RAW
 meta=json.loads((src/'idx877.json').read_bytes())['archived_snapshots']['closest']
 assert meta['available']and meta['status']=='200'and meta['timestamp']=='20190814005421'
 z=b.decode();assert re.search(r'wgRevisionId":(\d+)',z)[1]=='18716'
 t=['']+z.splitlines();v=[clean(i) for i in t]
 assert WHO in v[444] and '版权归'in v[440]and 'CC BY-SA 3.0'in v[1210]
 assert 'tieba.baidu.com/p/5142887996'in t[448]and 'tieba.baidu.com/p/5206667148'in t[449]
 assert v[450].startswith('完结')and v[451].startswith('2017-06-01')and v[452].startswith('2017-07-19')
 assert [n for n in range(471,1139)if re.match('<h[23]>',t[n])]==[471,472,696,780,932]
 assert v[930]==v[1138]=='（完）'and 'A线二、三章'in v[936]
 assert [n for n in range(471,1139)if re.search('歌|唱',v[n])]==[806]
 assert [n for n in range(471,1139)if re.search('许可|授权|禁转|版权|禁止转载',v[n])]==[492]
 rv=[n for n in range(471,1139)if v[n]]
 assert len(rv)==630
 rec={'旧页':meta['url'].replace('http://','https://',1),'版本':18716,'原响应SHA256':RAW,
 '引用':['https://tieba.baidu.com/p/5142887996','https://tieba.baidu.com/p/5206667148'],
 '页头与说明':{n:v[n]for n in [440,*range(443,454),936,1210]},
 '节点':[ [n,hx(t[n]),hx(raw(v[n]))] for n in rv]}
 return (json.dumps(rec,ensure_ascii=False,indent=1)+'\n').encode(),{n:raw(v[n])for n in rv}
def wikilines(original,key):
 a=take(original,LR,'data/wikitext/'+key+'.txt')
 w=['']+a.decode().splitlines()
 if key==TITLE:
  assert WHO in w[10]and '5142887996'in w[11]and '5206667148'in w[12] and '完结'in w[27]
  start,end=37,1313
 else:
  assert '风丰'in w[16]and '470134706'in w[17]and '未完结'in w[26]
  start,end=36,1301
 d={}
 for n in range(start,end+1):
  if w[n].startswith(('<','{{')):continue
  s=raw(w[n].strip().strip(' =').replace("'''","").replace("''","").replace('}}',''))
  if s:d[n]=s
 return d
def corpus(cloud):
 d=cloud/'014/2309'
 def read(name,key):
  b=(d/name).read_bytes();assert sha(b)==key
  return index(b)
 return read('版本/异题合稿.txt',OLD),read('00 存本.txt',STORED),read('02 整理正文.txt',FINAL),read('附录/001.txt',ALT)
def derive(v,pair):
 joined,stored,final,alt=pair
 assert list(v.values())==list(joined.values())and len(v)==630
 a={n:t for n,t in v.items()if n<=930}
 b={n:t for n,t in v.items()if n>=932}
 assert len(a)==441 and len(b)==189 and list(b.values())==list(alt.values())
 assert v[636]==v[714]and v[1064]==v[1065]
 assert len(set(a.values()))==440 and len(set(b.values()))==188
 assert len(v[1064])==67 and len(v[636])==81
 assert list(stored)==list(final)and len(a)==len(stored)
 assert [i for i in stored if stored[i]!=final[i]]==[457]and final[457]==stored[457]+'”'
 assert [i for i,j in zip(a,stored)if a[i]!=stored[j]]==[751]and a[751].replace('?', '·',1)==stored[547]
 assert '·'in v[1018]
 red=[(n,j.start()+1,len(j[0]))for n,s in v.items()for j in re.finditer('[*＊□�×]+',s)]
 assert red==[(1023,162,2),(1077,166,3),(1094,12,2),(1107,2,2),(1113,36,2),(1114,22,2)]
 assert v[1077][:165]==v[844][:165]and v[1077][168:]==v[844][168:]
 assert v[1023][114:161]==v[755][110:157]and v[1023][163:]==v[755][159:]
 normA=norm(''.join(a.values()))
 seqs={normA[i:i+30]for i in range(len(normA)-29)}
 def shared(z):
  cover=set()
  for i in range(len(z)-29):
   if z[i:i+30]in seqs:cover.update(range(i,i+30))
  return len(cover)
 def rg(lo,hi):
  return ''.join(t for n,t in v.items()if lo<=n<=hi)
 assert len(normA)==38276
 text=norm(rg(940,1138))
 assert len(text)==15808 and shared(text)==10285
 diag=[]
 for lo,hi,label in [(471,694,'A线第一章 天外来客'),(696,778,'A线第二章 谎言的开始'),(780,930,'A线第三章 戈计划'),(932,936,'B线题名及改写说明'),(940,969,'B线提案与约谈'),(970,1044,'B线会场及史纲'),(1045,1076,'B线名义之争至表决'),(1077,1138,'B线远航至珍珠港')]:
  z=rg(lo,hi);u=norm(z)
  diag.append([str(q)for q in ['2309',label,lo,hi,sum(lo<=i<=hi for i in v),len(z),len(u),shared(u)if lo>=940 else '',hx(z)]])
 assert [r[5]for r in diag]==['20957','9272','12877','81','1929','7273','3301','5265']
 return diag
def positions(v,pair,orig):
 joined,stored,final,alt=pair
 long,short=orig
 assert list(v.values())==list(long.values())and len(short)==628
 ns=dict(zip(list(v)[1:-1],short))
 assert [i for i,j in ns.items()if v[i]!=short[j]]==[1018]
 assert v[1018].replace('·','?',1)==short[ns[1018]]
 result=[]
 for i,old,lin,at in zip(v,joined,long,[*final,*alt]):
  s=v[i];q=(final if i<932 else alt)[at]
  tag={471:'知乎版无A线总题',636:'与714跨场纪年',700:'选本补闭引',714:'与636跨场纪年',751:'存本已校人名分隔符',806:'仅有曲名',930:'A线完',936:'改写说明',1018:'知乎版人名分隔符异写',1023:'双星，旁证755',1064:'同下行',1065:'同上行',1077:'三星，旁证844',1094:'双星',1107:'双星',1113:'双星',1114:'双星',1138:'B线完，知乎版无此标记'}.get(i,'')
  result.append([str(t)for t in ['2309',i,lin,ns.get(i,''),old,'选本'if i<932 else '附录001',at,len(s),hx(s),hx(q),tag]])
 return result
def check(pub,private=None,src=None,proof=None,original=None,north=None):
 def read(name,h):
  b=(HOME/(name+'-157.csv')).read_bytes();assert sha(b)==h
  return list(csv.reader(io.StringIO(b.decode('utf-8-sig'))))[1:]
 def pubrows(path):
  data=take(pub,PR,path+'.csv').decode('utf-8-sig')
  return [rr for rr in csv.DictReader(io.StringIO(data))if rr['编号']=='2309']
 pos=read('branch-lines','14ef87708e51e6de38fc997486f153bfd168e36c5351b743ddb550fd7d645d69')
 diag=read('branches','3440fdfa6b3513625e53a1b2d4de46cc826202757e6a604310a8e6b309c7a2cd')
 assert len(pos)==630 and len(diag)==8
 pro,=pubrows('production/list');cat,=pubrows('sources/cloud/ready')
 assert pro['作品']==cat['作品']==SHORT and pro['可开始制作']=='是'
 assert cat['存本SHA256']==FINAL and pro['版本指纹']and FINAL.startswith(pro['版本指纹'])
 assert cat['署名']=='风丰'and 'B线'in cat['选用范围']
 ann,=pubrows('sources/cloud/annex-014')
 assert ann['SHA256']==ALT and ann['非空白字符']=='17849'
 files=[take(pub,PR,f'sources/cloud/text/2309/chapters/{j:03}.txt')for j in range(1,4)]
 body=take(pub,PR,'sources/cloud/text/2309/manuscript.txt')
 assert b''.join(files)==body and sha(body)==FINAL
 assert [len(raw(z.decode()))for z in files]==[20957,9273,12877]
 a=index(body)
 assert len(a)==441 and [(int(rr[6]),rr[9])for rr in pos[:441]]==[(n,hx(s))for n,s in a.items()]
 assert [rr[1]for rr in pos if rr[8]!=rr[9]]==['700','751']
 assert sum(int(rr[7])for rr in pos)==60955
 if north:
  lines=take(north,BR,'content/beichao/707639.md').decode().splitlines()
  assert TITLE in lines[385]and WHO in lines[385]
 evidence=None;v=None
 if src:
  evidence,v=genproof(src);assert sha(evidence)==PROOF
 if proof:
  b=proof.read_bytes();assert sha(b)==PROOF and (not evidence or evidence==b)
  evidence=b
 if evidence:
  obj=json.loads(evidence);assert obj['原响应SHA256']==RAW
  assert [(n,h)for n,_,h in obj['节点']]==[(int(r[1]),r[8])for r in pos]
 if private:
  pair=corpus(private/'cloud')
  actual=dict(zip([int(r[1])for r in pos],pair[0].values()))
  assert (v is None or v==actual) and derive(actual,pair)==diag
  v=actual
  assert [(n,hx(s)) for n,s in pair[3].items()]==[(int(r[6]),r[9])for r in pos[441:]]
  ls=['']+[clean(x)for x in (private/'cloud/135/directory.tmp').read_text(encoding='utf-8').splitlines()]
  assert ls[11749:11752]==['877',TITLE,WHO]and ls[11756]=='完结'
  for f in sorted((private/'records/audio').glob('*.*')):
   s=f.read_text(encoding='utf-8-sig')
   if f.suffix=='.json':s=json.dumps(json.loads(s),ensure_ascii=False)
   assert not re.search(r'天外来客|虚假的谎言|戈计划|风丰|tangkai0080|5142887996|5206667148|470134706',s)
 if original:
  orig=[wikilines(original,name)for name in (TITLE,SHORT)]
  assert [(n,hx(s))for n,s in orig[0].items()]==[(int(r[2]),r[8])for r in pos]
  assert [(n,hx(s))for n,s in orig[1].items()]==[(int(r[3]),r[8] if r[1]!='1018'else hx(orig[0][int(r[2])].replace('·','?',1)))for r in pos if r[3]]
  if private:assert positions(v,pair,orig)==pos
 print('2309 逐行版本与章节对照核合。核验范围',*[k for k,b in locals().items()if k in ('pub','private','src','proof','original','north') and b])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for name in ['pub','--private','--src','--proof','--original','--north']:p.add_argument(name,type=Path)
 check(**vars(p.parse_args()))
