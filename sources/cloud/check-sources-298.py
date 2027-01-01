"""私存库根目录、原库根目录。核题录、来源、引用和回执。"""
from pathlib import Path
import csv,hashlib,json,subprocess,sys,urllib.parse
if not __debug__:raise SystemExit('需启用断言')
C=Path(__file__).resolve().parent
V,O=map(Path,sys.argv[1:])
def read(n):return list(csv.DictReader((C/(n+'.csv')).open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
links=read('zhihu-links-298')
pages={}
for r in links:
 url=r['题录位置']
 path,ln=urllib.parse.unquote(url).split('/blob/')[1].split('#L')
 rev,f=path.split('/',1)
 assert rev=='a4f7b3385a6ddd115abd1633f8e205a67c60076f'and f=='data/wikitext/'+r['旧页']+'.txt'
 if f not in pages:
  pages[f]=subprocess.check_output(['git','-C',O,'show',rev+':'+f]).decode().splitlines()
 row=pages[f][int(ln)-1]
 assert r['原链'] in row and r['原链题名']in row and sha(row.encode())==r['题录行SHA256']
for t in read('forum-refs-298'):
 name={'11535':'lg47','22108':'lg49','7954':'lg49'}[t['主题号']]
 d=json.loads((V/'records/sources'/name/(t['主题号']+'.json')).read_bytes())
 a,=[r for r in d['posts'] if str(r['pid'])==t['发文号']]
 assert d['key']==t['原号'] and sha(a['txt'].encode())==t['原字段SHA256']
 assert a['author']==t['回复作者'] and ','.join(str(x['n'])for x in d['posts'])==t['存档楼序']
 if t['编号']=='S0401':assert 'https://zhuanlan.zhihu.com/p/339377456'in a['txt']
 else:assert '量子玫瑰 发表于'in a['txt'] and a['quoted']
receipts=read('receipts-298')
for r in receipts:
 b=(V/'cloud/298/回执'/r['回执文件']).read_bytes()
 assert sha(b)==r['回执SHA256'] and json.loads(b)=={'url':r['地址'],'archived_snapshots':{}}
assert len(links)==102 and len({x['地址']for x in receipts})==23
assert {x['原链']for x in links if x['操作']=='本次查档'}=={x['地址']for x in receipts if x['查档对象']not in ['官坛主题','上篇目录原链']}
print('102题录行、3个取证位置、23个地址的回执核合')
