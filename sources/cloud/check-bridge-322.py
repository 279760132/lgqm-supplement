"""离线核对四个目录入口、五部作品存稿和受贿章缺口。"""
import csv,json,hashlib,sys
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
def sha(z):return hashlib.sha256(z).hexdigest()
def read(p):
 with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def info(p,v,a):
 c=p/'sources/cloud'
 roots={r['编号']:r for r in read(c/'catalog.csv')}
 units=[];idx=[];w=[];terms=[]
 for k,tag,chars,amt,points in [
  ('S0005','200',23418,6,{260:'第六章实收末行，下一章旧目录指向31楼'}),
  ('S0052','206',8924,4,{102:'第四章实收末行，向后追第五至十七章'}),
  ('S0164','021',72499,31,{2101:'程东问及分地受贿',2103:'刘疙瘩反应',2105:'叙事回到前一天午后',2109:'程东与张朝阳谈举报',2117:'首个姓名疑误，后文同名指被议论者',2121:'由程东判断张朝阳言下之意',2123:'程东追问处置方案',2161:'张朝阳离开',2171:'叙事回到程东面前的刘疙瘩',2173:'承认有人请托，不能补受贿过程'}),
  ('S0215','043',12109,8,{107:'第十楼第7至29行缺段之前',109:'缺段之后，另核叙述'}),
  ('S0228','043',9585,8,{187:'第189至211行缺段之前',189:'缺段之后，另核叙述'})]:
  d=v/'cloud'/tag/k
  body=(d/'02 整理正文.txt').read_bytes()
  seq=[x for x in read(c/f'chapters-{tag}.csv') if x['编号']==k]
  assert len(seq)==amt and len(''.join(body.decode().split()))==chars
  assert sha(body)==roots[k]['存本SHA256']
  seen=[]
  for z in seq:
   num=int(z['顺序']);buf=(d/f'分章/{num:03}.txt').read_bytes()
   assert sha(buf)==z['SHA256'] and buf==b''.join(body.splitlines(True)[int(z['起行'])-1:int(z['止行'])])
   seen.append(buf)
   units.append([k,tag,num,z['分件名'],z['起行'],z['止行'],z['非空白字符'],sha(buf),z['来源']])
  assert body==b''.join(seen)
  for i,note in points.items():
   row,=[z for z in seq if int(z['起行'])<=i<=int(z['止行'])]
   line=body.decode().splitlines()[i-1]
   assert line.strip()
   w.append([k,i,row['顺序'],i-int(row['起行'])+1,note,sha(line.encode()),row['来源']])
  if k=='S0164':
   old=(v/'library/临高启明同人官坛八辑/分书/S0164 虾夷拓殖团/分件/026 第 275 楼.txt').read_text().splitlines()[12]
   assert old==body.decode().splitlines()[2116] and old.startswith('刘疙瘩心念电转') and old.count('刘疙瘩')==2
   assert '受贿'in(d/'附录/003.txt').read_text()
   candidate=old.replace('刘疙瘩','程东',1)
   trial=[k,532510270,2117,13,1,'刘疙瘩','程东',sha(old.encode()),sha(candidate.encode()),'试校。主稿未改，保留第二处人名',seq[25]['来源']]
   assert '给张朝阳' in old and '这刘疙瘩' in old
  if k=='S0005':
   assert '31楼更新第七章' in (d/'原帖/532624043.txt').read_text()
   for r in read(p/'sources/parts.csv'):
    if r['编号']!=k or r['序号'] not in ['9','31','91','92']:continue
    receipt=a/(k+'-'+r['序号']+'.json');j=json.loads(receipt.read_bytes())
    assert j['url']==r['定位'] and j['archived_snapshots']=={}
    idx.append([k,r['序号'],r['题名'],r['定位'],'查档未返回快照',sha(receipt.read_bytes())])
 for k,query,qty,links in json.loads((a/'github.json').read_text()):
  assert not qty and not links
  terms.append([k,'GitHub代码，默认分支',query,qty,'未取到所缺原文','2027-01-02'])
 assert len(idx)==4 and len(units)==57 and len(w)==16 and len(terms)==5
 return {'bridge-pieces':units,'bridge-sites':w,'bridge-trial':[trial],'bridge-index':idx,'bridge-search':terms}
def check(p,v):
 c=p/'sources/cloud'
 for n,b in info(p,v,v/'cloud/322/查档').items():
  assert [list(map(str,r))for r in b]==[list(z.values())for z in read(c/(n+'-322.csv'))],n
 print('五稿57分件，16处接续点，四处查档与五次检索，试校保留双版本指纹')
if __name__=='__main__':check(*map(Path,sys.argv[1:3]))
