"""传入私存库和北朝库。复核六处题名近句，不在表内保存原文或私存路径。"""
import csv,json,hashlib,sys,subprocess,io
from pathlib import Path
if not __debug__:raise SystemExit('须启用断言')
v,b=map(Path,sys.argv[1:]);d=Path(__file__).parent
build=__name__=='__assemble__'
base=d/'raw'if build else v/'cloud/392'
def read(f):return list(csv.reader(f.open(encoding='utf-8-sig')))[1:]
def sha(s):return hashlib.sha256(s).hexdigest()
old=read(base/'paths.csv');new=read(d/'matches-392.csv')
assert len(old)==len(new)==6
for (k,u,p),(key,title,label,ln,term,col,note,h1,h2,url) in zip(old,new,strict=True):
 assert k==key and u==label
 if u.startswith('北朝'):
  assert p.startswith('d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa:content/beichao/')
  src=subprocess.check_output(['git','-C',b,'show',p])
  assert url.endswith('/'+p.split(':')[1]+'#L'+ln)
 else:
  path=(v/p).resolve();assert path.is_relative_to(v.resolve())
  src=path.read_bytes()
 line=src.splitlines(True)[int(ln)-1]
 assert sha(src)==h1 and sha(line)==h2 and title not in src.decode()
 assert line.decode().index(term)+1==int(col)
rr=[['编号','序','入口','目标日期','结果','回执SHA256']]
for i,(k,url,ts) in enumerate(json.loads((base/'entries.json').read_text())):
 buf=(base/'查档'/f'{i}.json').read_bytes();o=json.loads(buf)
 assert o['url']==url and o['timestamp']==ts and not o['archived_snapshots']
 rr.append([k,i,url,ts,'未返回快照',sha(buf)])
assert len(rr)==7
q=io.StringIO();csv.writer(q,lineterminator='\n').writerows(rr);f=d/'receipts-392.csv'
if build:f.write_bytes(q.getvalue().encode('utf-8-sig'))
assert f.read_bytes()==q.getvalue().encode('utf-8-sig')
print('392 三题六处近句与六份回执核合')
