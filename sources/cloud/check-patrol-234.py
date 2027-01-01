"""核 S0345 相关发文及三份异署选本。参数为补遗、原档、北朝、历史发文压缩包。"""
from pathlib import Path
import sys,hashlib,csv,subprocess,json,gzip,os
if not __debug__:raise SystemExit('请启用断言')
P,V,N,T=map(Path,sys.argv[1:]);C=P/'sources/cloud'
def rows(name):return list(csv.DictReader((C/(name+'.csv')).open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def get(tag,k,count):
 d=V/'cloud'/tag/k
 b=(d/'02 整理正文.txt').read_bytes()
 ps=[x for x in rows('chapters-'+tag)if x['编号']==k]
 assert len(ps)==count
 chunks=[]
 for j,r in enumerate(ps,1):
  piece=(d/f'分章/{j:03}.txt').read_bytes();assert sha(piece)==r['SHA256'];chunks.append(piece)
 assert b==b''.join(chunks)
 return ['']+b.decode().splitlines()
s=get('090','2160-01',4)
z=['']+subprocess.check_output(['git','-C',N,'show','d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa:content/beichao/743952.md']).decode().splitlines()
y=next(json.loads(t)for t in gzip.open(T,'rt')if '"tid": 743952,'in t)
a,=[x for x in y['posts']if x['pid']==12568461]
assert y['tid']==743952 and a['uid']==y['author']and a['post_time']=='2018-11-20 12:56:29'and a['post_time']in z[354]
assert [i for i,t in enumerate(s)if '赵贵'in t]==[285] and [i for i,t in enumerate(s)if '酱油元老'in t]==[123]
assert '赵贵痛打酱油元老'not in ''.join(s)+''.join(z)
assert '沈嘉'in s[293]and '继续巡逻'in s[297]
table=[]
for i in range(285,298,2):
 u=z[i+71];v=s[i];assert ''.join(u.split())==''.join(v.split())
 table.append(dict(关联线索='S0345',存档号='2160-01',发文号='12568461',北朝行=str(i+71),选本行=str(i),原行SHA256=sha(u.encode()),选本行SHA256=sha(v.encode()),比较='字节同'if u==v else'仅空白差异'))
assert rows('patrol-234')==table
for tag,k,count,terms in [('088','2804',2,['赵贵痛打酱油元老']),('016','2684',1,['剑客春秋','13322']),('040','2213',59,['DonaldF','伪更初号班的社会实践课题'])]:
 b=''.join(get(tag,k,count));assert all(t not in b for t in terms)
assert 'opteron'in (V/'cloud/040/2213/附录/013.txt').read_text().lower()
print('核合北朝固定发文及两季、一篇、59节对照')
