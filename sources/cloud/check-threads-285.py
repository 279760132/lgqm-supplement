"""核对北朝目录与原始分帖表。参数为北朝备份仓库、可选的私库。"""
import csv,hashlib,json,re,subprocess,sys
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
p=Path(__file__).resolve().parent
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return ''.join(s.split())
rev='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
lines=subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':content/beichao/613300.md']).decode().splitlines()
parts=[x for x in rows(p.parent/'parts.csv') if x['编号'] in ['S0686','S0693']]
r=rows(p/'receipts-285.csv')
assert len(r)==len(parts)==7 and len(set(x['定位']for x in parts))==7
assert [int(x['前表行'])for x in r]==[170,172,330,334,336,340,338]
for a,x in zip(parts,r):
 assert all(a[k]==x[k]for k in ['编号','序号','题名','定位'])
 raw=lines[int(x['前表行'])-1]
 assert sha(raw.encode())==x['前表行SHA256']
 url=x['定位'].replace('https:','http:')
 assert url in raw and norm(x['题名']) in norm(raw) and raw.startswith(x['前表序号'])
 if x['后表行']:
  raw=lines[int(x['后表行'])-1]
  assert url in raw and '主题作者:huang20831'in norm(raw)
 else:assert x['编号']=='S0693' and '装甲企鹅'in x['题名']
 if x['回执文件'] and len(sys.argv)>2:
  b=(Path(sys.argv[2])/'cloud/285/回执'/x['回执文件']).read_bytes()
  d=json.loads(b)
  assert sha(b)==x['回执SHA256'] and d['url']==x['定位'] and not d['archived_snapshots'] and not d.get('error')
assert '圣诞特别篇'in lines[331] and '2778329352' in lines[331]
assert [x['题名'].split('1910 ')[1].split('（')[0]for x in r[3:]]==['第二章','第三章','第四章','第五章']
print('两部七帖、五个续帖、两处账号通过')
