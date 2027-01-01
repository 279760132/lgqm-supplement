"""第163批，逐行核验题为两则、实际三则的兰度逸闻。首参为私存该批目录。"""
from pathlib import Path
import argparse,csv,hashlib,html,json,re,subprocess,unicodedata
from urllib.parse import unquote
if not __debug__:raise SystemExit('请启用断言')
HOME=Path(__file__).parent
K='S0910';TITLE='新生（东）罗马帝国皇帝兰度逸闻两则';WHO='ziming zhang'
RAW='f712ebfd7c26213c96642e25b01033b7868cf69a28f5129b141ee4433911dadb'
PID='28675253';REV='16515'
BR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
MAIN=[('其一',[487,494,*range(496,509)]),('其二',[514,*range(516,524)]),('其三',[529,531,532,*range(535,541)])]
ANN=[('题图说明',[488]),('地名征询',[545]),('参考来源及题图署名',[555,556,557,561])]
IDS=sorted(i for _,ns in MAIN+ANN for i in ns)
ITALICS=[497,501,505,508,519,*range(535,540)]
def sha(b):return hashlib.sha256(b).hexdigest()
def clean(s):return html.unescape(re.sub('<[^>]*>','',s)).strip()
def size(s):return len(''.join(s.split()))
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold()if c.isalnum())
def extract(src):
 b=(src/'idx948.tmp').read_bytes();assert sha(b)==RAW
 meta=json.loads((src/'idx948.json').read_bytes())['archived_snapshots']['closest']
 url=meta['url'].replace('http://','https://',1)
 assert meta['available']and meta['status']=='200'and unquote(url)=='https://web.archive.org/web/20201204170511/https://lgqm.huijiwiki.com/wiki/'+TITLE
 s=b.decode();assert re.search('wgRevisionId":(\\d+)',s)[1]==REV
 t=['']+s.splitlines();v=[clean(z)for z in t]
 assert v[435]==v[463]==TITLE and '版权归'in v[462]and WHO in v[465]
 assert '知乎'in v[465]and 'zhuanlan.zhihu.com/p/'+PID in t[469]and v[470].startswith('完结')
 assert v[471].startswith('2017-08-22')and v[472].startswith('2017-08-22')
 assert '未经特别声明'in v[635]and 'CC BY-SA 3.0'in v[635]
 assert not re.search('转载|授权|严禁|许可|演播|有声|改编|拒转|[歌曲唱]', ''.join(v[463:569]))
 assert [n for n in range(482,569)if v[n]]==IDS
 assert [n for n in IDS if '<small><i>'in t[n]]==ITALICS
 assert [n for n in IDS if '<h2>'in t[n]]==[494,514,529]
 assert [v[n]for n in range(476,479)]==['1 其一','2 其二','3 其三']
 assert [n for n in range(462,569)if '<img'in t[n]]==[464]and 'No_Portrait.jpg'in t[464]
 ref=[re.search('href="([^"]+)"',t[i])[1]for i in (469,488)]
 assert 'pic2.zhimg.com/'in ref[1]and ref[1].endswith('.png')
 def role(n):
  if n in ITALICS:return '含小字斜体'
  if n in (494,514,529):return 'h2'
  if n in (487,488,545,555,556,557):return 'quote'
  if n==561:return 'div'
  return 'p'
 obj={'旧页':url,'版本':REV,'原响应SHA256':RAW,'页头':'\n'.join(v[462:474]),'引用':ref,'节点':{n:[role(n),v[n]]for n in IDS},'图片':[[488,v[488],ref[1]]],'原行SHA256':{n:sha(t[n].encode())for n in IDS},'页脚':v[635]}
 return json.dumps(obj,ensure_ascii=False,indent=1).encode()
def build(k,d,write=False):
 assert k==K
 obj=json.loads((d/'原页.json').read_bytes());q={int(i):e[1]for i,e in obj['节点'].items()}
 assert list(q)==IDS and len(q)==39 and all(q[at]==name for name,at in zip(['其一','其二','其三'],[494,514,529]))
 assert WHO in obj['页头']and TITLE in obj['页头']and '完结首次发布'in obj['页头']
 assert [int(n) for n,(role,z)in obj['节点'].items()if role=='含小字斜体']==ITALICS
 assert '16XX年Y月'in q[496]and '某地'in q[496]
 assert all(q[n].startswith('第'+j+'天')for n,j in zip(range(535,541),'一二三四五六'))
 assert all(q[n].count('【')==q[n].count('】')==1 for n in range(535,540))and '【'not in q[540]
 assert q[545].startswith('（')and '）'not in q[545]and q[561]=='【参考】'
 assert q[555].startswith('src1')and q[556].startswith('src2')and 'pixiv'in q[557]
 assert all(q[n].startswith('(')and q[n].endswith('）')for n in (501,505))
 def save(f,b):
  if write:f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
  assert f.read_bytes()==b
 rows=[];parts=[]
 for typ,bundles in [('分章',MAIN),('附录',ANN)]:
  for j,(label,ns) in enumerate(bundles,1):
   b=('\n'.join(q[n]for n in ns)+('\n\n'if typ=='分章'and j<3 else '\n')).encode()
   save(d/typ/f'{j:03d}.txt',b)
   rows.append([K,typ,str(j),label,','.join(map(str,ns)),str(size(b.decode())),sha(b)])
   if typ=='分章':parts.append(b)
 assert [int(r[-2])for r in rows]==[514,231,247,18,18,72]
 b=b''.join(parts);s=b.decode();hl=[z for z in s.splitlines()if z]
 assert size(s)==992 and len(hl)==len(set(hl))==33
 assert all(t.count('“')==t.count('”')and t.count('(')+t.count('（')==t.count('）')for t in hl)
 assert not re.search('[＊*■□�]',s)
 save(d/'00 存本.txt',b);save(d/'02 整理正文.txt',b)
 return rows
def check(drafts,src=None,private=None,north=None,cloud=None):
 d=drafts/K
 with (HOME/'witness-163.csv').open(encoding='utf-8-sig')as f:row,=list(csv.DictReader(f))
 data=(d/'原页.json').read_bytes();obj=json.loads(data)
 assert row['编号']==K and row['归档SHA256']==sha(data)and row['目录序号']=='948'
 assert obj['旧页']==row['快照']and obj['原响应SHA256']==row['响应SHA256']==RAW
 assert obj['版本']==row['修订']==REV and row['节点数']=='39'and row['原发号']==PID
 assert '/p/'+PID in obj['引用'][0]and len(obj['图片'])==1 and obj['图片'][0][0]==488
 actual=build(K,d)
 with (HOME/'positions-163.csv').open(encoding='utf-8-sig')as f:assert list(csv.reader(f))[1:]==actual
 if src:assert data==extract(src)
 if north:
  b=subprocess.check_output(['git','-C',north,'show',BR+':content/beichao/753128.md'])
  assert TITLE in b.decode().splitlines()[457]
 if private:
  s=['']+[clean(l)for l in (private/'cloud/135/directory.tmp').read_text(encoding='utf-8').splitlines()]
  assert s[12672:12675]==['948',TITLE,WHO.replace(' ','')]and s[12679]=='完结'
  ref='5ebc20cd8fe66bc5e534edde1b6ea3e69ba95579'
  files=subprocess.check_output(['git','-C',private,'ls-tree','-rz','--name-only',ref,'records/audio']).decode().strip('\x00').split('\x00')
  assert len(files)==7
  for p in files:
   s=subprocess.check_output(['git','-C',private,'show',ref+':'+p]).decode('utf-8-sig')
   if p.endswith('.json'):s=json.dumps(json.loads(s),ensure_ascii=False)
   assert not re.search('兰度[逸轶]闻|罗马帝国皇帝兰度|28675253|兰度一世|向君士坦丁堡前进',s)
 if cloud:
  x=norm((d/'02 整理正文.txt').read_text(encoding='utf-8'))
  y=norm((cloud/'text/2036/manuscript.txt').read_text(encoding='utf-8'))
  assert x[:12]==y[1661:1673]and x[12]!=y[1673]
 print('S0910 三则、六日标题、三项附录、39个原页节点及整理本指纹核合')
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for opt in ['drafts','--src','--private','--north','--cloud']:p.add_argument(opt,type=Path)
 check(**vars(p.parse_args()))
