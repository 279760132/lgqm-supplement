"""离线复核旧 SVN 归档的项目许可、目录、三件 DOCX 与项目选本，仅读文件。"""
import csv,hashlib,io,json,re,struct,subprocess,sys,unicodedata,zipfile,zlib
from collections import defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET
PUB='d4406a05d36dd361627aef1d7679c25ae8b83dce'
BASE='https://storage.googleapis.com/google-code-archive'
PROJECT=BASE+'/v2/code.google.com/lingaoqiming/project.json'
SOURCE=BASE+'-source/v2/code.google.com/lingaoqiming/source-archive.zip'
SIZE=916936085
TAIL='60641598153ecf3fbba070aaad45b9907ec41c5631f40cec68e806ee055d1aa1'
HASH={'台湾攻略':(127450735,750546,'926294d71f8b3d536004afa7d6367c59937ddfd18fed1af31b52bd952b087894','haonan3344'),
      '人物记':(898380965,106704,'4c5cbb0ceb2b799f064088fe77ff951c85c6451a6819e7abc7ceed41a04ebca9','knower'),
      '大事记':(900319737,73534,'26b3e9457854329ac3eddf2ac4ff9b71fd08dc3698886bc3b87788a96a4dff89','knower')}
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def part(root,a,b):
 f=root/('range-%d-%d'%(a,b))
 if f.is_file():raw=f.read_bytes()
 else:
  path=root/'source-archive.zip'
  assert path.stat().st_size==SIZE
  with path.open('rb')as z:z.seek(a);raw=z.read(b-a)
 assert len(raw)==b-a
 return raw
def decode(s):
 try:return s.encode('cp437').decode('utf-8')
 except UnicodeError:return s
def items(root):
 proj=(root/'project.json').read_bytes()
 assert sha(proj)=='ce732fdb5e1874f3e92d8025c434bf615f9790146f1e412c953eb6555f6d3e77'
 p=json.loads(proj);assert p['name']=='lingaoqiming'and 'Creative Commons 3.0 BY-NC-SA'in p['description']
 tail=part(root,SIZE-1048576,SIZE);assert sha(tail)==TAIL
 index=zipfile.ZipFile(io.BytesIO(tail)).infolist()
 names={decode(e.filename):e for e in index if '/.svn/'not in e.filename}
 assert len(index)==4025 and len(names)==912
 result={}
 for name,(start,zsize,digest,author)in HASH.items():
  path,=[p for p in names if p.endswith('/'+name+'.docx')]
  x=names[path];assert x.header_offset+SIZE-len(tail)==start and x.compress_size==zsize
  b=part(root,start,start+zsize+256)
  fields=struct.unpack_from('<4s5H3I2H',b)
  assert fields[0]==b'PK\x03\x04' and fields[3]==x.compress_type
  offset=30+fields[-1]+fields[-2]
  doc=b[offset:offset+zsize]
  if fields[3]==8:doc=zlib.decompress(doc,-15)
  assert sha(doc)==digest and len(doc)==x.file_size and zlib.crc32(doc)==x.CRC
  xml=zipfile.ZipFile(io.BytesIO(doc)).read('word/document.xml')
  w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
  paras=[''.join(t.text or ''for t in p.iter(w+'t'))for p in ET.fromstring(xml).iter(w+'p')]
  paras=[s.strip()for s in paras if s.strip()]
  assert paras[0]==name and any('编制' in s and author in s for s in paras[:12])
  result[name]=norm(''.join(paras))
 return names,result
def verify(pub,archive,private=None):
 def git(path):return subprocess.check_output(['git','-C',pub,'show',PUB+':'+path]).decode('utf-8-sig')
 scope=(pub/'sources/cloud/scope-115.csv').read_bytes()
 assert sha(scope)=='df17f7323ed4c046750db89ea4ce71263a4b10f640743ff8047a90a13a6d7dc6'
 rows=list(csv.DictReader(io.StringIO(scope.decode('utf-8-sig'))))
 before=list(csv.DictReader(io.StringIO(git('sources/cloud/scope-114.csv'))))
 assert len(before)==91 and {r['编号']for r in rows}-{r['编号']for r in before}=={'2479-03'}
 old=list(csv.DictReader(io.StringIO(git('sources/cloud/scope-112.csv'))))
 assert len(rows)==92 and len(old)==88
 assert {r['选本SHA256']for r in old}<{r['选本SHA256']for r in rows}
 base=[r.split(' | ')[1].lstrip('[').split('](')[0] for r in git('sources/remaining-leads-14.md').splitlines() if r.startswith('| S0')]
 assert len(base)==506
 names,par=items(archive)
 keys={norm(x.rsplit('/',1)[-1].rsplit('.',1)[0]) for x in names if not x.endswith('/')}
 equal=[k for k in base if norm(k)in keys]
 assert not equal and sum(not n.endswith('/')for n in names)==743
 assert {k:len(v)for k,v in par.items()}=={'台湾攻略':13099,'人物记':27728,'大事记':11892}
 print('目录去版本控制项912个。十四辑506题与去扩展名文件名归一相同数',len(equal))
 if not private:return
 grams=defaultdict(list)
 for title,s in par.items():
  for i in range(len(s)-14):grams[s[i:i+15]].append((title,i))
 hits={};count=0
 for r in rows:
  k=r['编号'];a=private/'cloud'/r['核稿批次']/k
  files=sorted((a/'分章').glob('*.txt'));count+=len(files)
  b=b''.join(f.read_bytes()for f in files)
  assert len(files)==int(r['正文分件'])and b==(a/'02 整理正文.txt').read_bytes()and sha(b)==r['选本SHA256']
  t=norm(b.decode())
  for j in range(len(t)-14):
   for title,i in grams.get(t[j:j+15],()):
    s=par[title]
    if i and j and s[i-1]==t[j-1]:continue
    l=15
    while i+l<len(s) and j+l<len(t) and s[i+l]==t[j+l]:l+=1
    hits[k,title]=max(hits.get((k,title),0),l)
 assert hits=={('2700','人物记'):15}and count==242
 assert sha(par['人物记'][7005:7020].encode())=='19ab075f05b3f024586a814deb4e34cb3a1e6b72d1683b59167a34e13c474c73'
 print('核对92项分件总数',count,'连续15归一字以上的最长片段',hits)
if __name__=='__main__':
 if len(sys.argv)not in (3,4):sys.exit('用法：python3 check-archive-116.py 补遗库 GoogleCode目录 [授权存档库]')
 verify(*map(Path,sys.argv[1:]))
