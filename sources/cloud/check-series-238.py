"""核系列前篇原注、公开分件与新查回执。补遗根目录、原件根目录。"""
import csv,hashlib,sys,json
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
P,V=map(Path,sys.argv[1:3]);C=P/'sources/cloud'
def table(stem):return list(csv.DictReader((C/(stem+'.csv')).open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
evidence=[]
for k,t,terms,order in [('S0407','021',['第一个故事'],'第一篇'),('S0437','018',['第二个故事','梅花社','4314','契卡档案','契卡楼档案'],'第二篇'),('S0563','021',['第三个故事','梅花社','禁婆案','4314','4858'],'第三篇'),('S0468','014',['第一部分完结','第七章','2021年11月14日'],'王锡人物志第一部分')]:
 a=next(x for x in table('annex-'+t)if x['编号']==k and x['顺序']=='1')
 b=(V/'cloud'/t/k/'附录/001.txt').read_bytes();s=b.decode()
 assert sha(b)==a['SHA256'] and all(w in s for w in terms)
 textdir=C/'text'/k
 body=(textdir/'manuscript.txt').read_bytes();pieces=sorted((textdir/'chapters').glob('*.txt'))
 assert b''.join(f.read_bytes()for f in pieces)==body
 r=next(x for x in table('text/index')if x['编号']==k)
 assert sha(body)==r['选本SHA256']
 assert all(t0 not in body.decode()+s for t0 in ['雨中人','熊的故事','王锡传'])
 idx='、'.join(str(i)for i,l in enumerate(s.splitlines(),1)if any(t0 in l for t0 in terms))
 evidence.append([k,r['作品'],r['署名'],order,t,idx,a['来源'],sha(b),str(len(pieces)),sha(body)])
if '--export'in sys.argv:
 with open('series-238.csv','w',encoding='utf-8-sig',newline='')as out:
  w=csv.writer(out,lineterminator='\n');w.writerow('原号 作品 署名 作者说明次序 原批次 附录一行号 原址 附录SHA256 正文分件 正文SHA256'.split());w.writerows(evidence)
else:
 assert [list(x.values())for x in table('series-238')]==evidence
 rs=table('receipts-238')
 assert len(rs)==len({x['原入口']for x in rs})==26
 for x in rs:
  b=(V/'cloud/238/回执'/x['文件']).read_bytes()
  assert sha(b)==x['回执SHA256'] and json.loads(b)['url']==x['原入口'] and not json.loads(b)['archived_snapshots']
print('四稿、四项作者说明及分件已核',sum(int(x[-2])for x in evidence))
