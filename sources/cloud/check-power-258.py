from pathlib import Path
import csv,hashlib,json
p=Path
import sys,subprocess
if not __debug__:raise SystemExit("请开启断言")
V,P,R=map(Path,sys.argv[1:4]);C=P/'sources/cloud';d=V/'cloud/258/2627'
w=subprocess.check_output(['git','-C',R,'show','a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/电力之春.txt'])
b=(V/'library/临高启明同人底稿续校/未完或缺文/2627 电力之春/02 正文.txt').read_bytes()
assert (d/'00 存本.txt').read_bytes()==b and (d/'旧页.txt').read_bytes()==w
assert '临高烧炭工'in w.decode() and '未完结'in w.decode()
o=b.decode().splitlines(True);x=w.decode().splitlines()
def sha(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def table(p,rs):
 assert list(csv.reader(p.open(encoding='utf-8-sig')))==[list(map(str,r))for r in rs]
base='https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext/电力之春.txt'
ch=[['编号','顺序','分件名','起行','止行','非空白字符','SHA256','来源']]
ann=[['编号','顺序','分件名','非空白字符','SHA256','来源']]
proof=[['编号','原稿起行','原稿止行','旧页起行','旧页止行','分件','附录','SHA256','处理']]
full=b''
for a,z,i,j,note in [(1,7,41,47,'原作定位、改写及作者说明'),(9,89,51,131,''),(91,91,136,136,'第一节注1'),(93,189,140,236,''),(191,301,238,348,''),(303,475,350,522,''),(477,477,524,526,'第五节标题及原页施工标记'),(479,595,528,644,''),(597,677,646,724,'')]:
 v=''.join(o[a-1:z]).encode()
 url=base+f'#L{i}-L{j}'
 if note:
  if a==477:v+=b'\n'+x[525].encode()+b'\n'
  k=len(ann);assert (d/f'附录/{k:03}.txt').read_bytes()==v
  ann.append(['2627',k,note,size(v),sha(v),url])
 else:
  v=(b'\n'if full else b'')+v
  k=len(ch);assert (d/f'分章/{k:03}.txt').read_bytes()==v
  ch.append(['2627',k,o[a-1].strip(),len(full.splitlines())+1,len((full+v).splitlines()),size(v),sha(v),url])
  full+=v
 proof.append(['2627',a,z,i,j,''if note else k,k if note else '',sha(v),note or '原题及现存正文全留'])
assert (d/'02 整理正文.txt').read_bytes()==full
table(d/'目录.csv',ch);table(d/'附录目录.csv',ann);table(C/'power-map-258.csv',proof)

assert x[525]=='{{正在施工}}'and x[523].startswith('==（五）')
for k,a,z,i,j,*_ in proof[1:]:
 text=''.join(x[i-1:j]).replace("'''",'')
 for q in range(a,z+1,2):assert o[q-1].strip() in text
assert size(full)==19197 and o[108].strip()==x[155].strip()==full.decode().splitlines()[98]
assert o[108][26:28]=='**'
for r in csv.DictReader((C/'power-access-258.csv').open(encoding='utf-8-sig')):
 data=(d.parent/'回执'/r['文件']).read_bytes()
 assert sha(data)==r['回执SHA256'] and json.loads(data)=={'url':r['原址'],'archived_snapshots':{}}
print('电力之春，现存六节、三附录及查档回执相符')
