"""从存档题录、服务器回执和提取的章节页元数据复验。加 --raw 可从原目录和作者页重提取。"""
import csv,sys,re,json,hashlib,argparse
from pathlib import Path
from lxml import html
def sha(s):return hashlib.sha256(s).hexdigest()
BOOK='https://web.archive.org/web/20131007081542/http://read.qidian.com/BookReader/2681851.aspx'
AUTHOR='https://web.archive.org/web/20130411024524/http://me.qidian.com:80/authorIndex.aspx?id=3262210'
def raw(p):
 b=(p/'book.html').read_bytes();a=(p/'author.html').read_bytes()
 assert sha(b)=='84ade203c24c5db3e1134e278a87fe2e582074bd25615e4e2589e23164fd8306'
 assert sha(a)=='924ac5daf0f8c4ec0262b2941cc0ec9e24aea47359ea0efa5a2d563a6b9777c9'
 z=html.fromstring(b.decode());l=b.decode().splitlines();s=a.decode().splitlines()
 assert '平成球圣2012'in s[288]and '地平天成'in s[288]and '3262210'in s[288]
 assert '续航1628'in s[299]and '2681851'in s[299]
 assert '地平天成'in l[464]and '公众作品'in l[481]and '800人'in l[476] and '临高系列'in l[583]
 assert '2013-07-19 03:14'in l[467]and '新书上传'in l[480]and '333439'in l[479]
 qs=z.xpath('//a[@itemprop="url" and contains(@href,"read.qidian.com/BookReader/2681851,")]')
 rows=[]
 for i,x in enumerate(qs):
  assert x.sourceline==665
  k=re.search(r'2681851,(\d+)\.aspx$',x.get('href')).group(1)
  w,day=re.fullmatch(r'字数：(\d+)\s+更新时间：(.+)',x.get('title')).groups()
  rows.append([k,x.text_content().strip(),int(w),day])
 return {'目录':rows,'页证据':[[kind,i,sha(lines[i-1].encode())]for kind,lines,idx in [('书目',l,[465,468,477,480,481,482,584,665]),('作者',s,[289,300])]for i in idx]}
def produce(d):
 pack=json.loads((d/'index.json').read_text())
 q=pack['目录']
 assert len(q)==len(set(x[0]for x in q))==66
 assert sum(x[2]for x in q[:2])==309 and sum(x[2]for x in q[2:])==333130
 nums='零一二三四五六七八九'
 def cn(i):
  if i<10:return nums[i]
  return (nums[i//10]if i>=20 else '')+'十'+(nums[i%10]if i%10 else '')
 titles=[]
 for i,(k,t,w,when) in enumerate(q):
  if i>=3:assert t.startswith('第'+cn(i-2)+'章'),(i,t)
  part='作品相关'if i<=1 else ('引子'if i==2 else '第一卷')
  titles.append(['S0682',i+1,part,i-2 if i>=3 else '',k,t,w,when,'http://read.qidian.com/BookReader/2681851,'+k+'.aspx',BOOK])
 report=[]
 for k in ['book','author','entry',*[q[i][0]for i in [0,2,3,16,21,65]]]:
  f=d/(k+'.json');x=json.loads(f.read_text());s=x['archived_snapshots'].get('closest',{})
  if k.isdecimal():assert x['url']==next(r[8]for r in titles if r[4]==k)
  y=pack['取页'].get(k,['','','','未返回快照'if not s else '有回执，尚未核取正文'])
  report.append(['S0682',k,x['url'],sha(f.read_bytes()),s.get('timestamp',''),s.get('url',''),*y])
 assert report[0][6]==BOOK and report[1][6]==AUTHOR
 return {'voyage-312.csv':titles,'voyage-access-312.csv':report}
if __name__=='__main__':
 if not __debug__:raise SystemExit('请启用断言')
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('private',type=Path);p.add_argument('--raw',type=Path)
 a=p.parse_args();d=a.private/'cloud/312/题录'
 if a.raw:
  data=json.loads((d/'index.json').read_text())
  for k,z in raw(a.raw).items():assert data[k]==z
 for f,r in produce(d).items():
  with Path(__file__).with_name(f).open(encoding='utf-8-sig')as h:assert list(csv.reader(h))[1:]==[list(map(str,x))for x in r]
  print(f,len(r),'行复核')
