"""第104批，固定快照核验新增九项、分署及回帖证据。只读本地 Git。"""
import csv, hashlib, io, subprocess, sys, runpy, re
from pathlib import Path
from functools import lru_cache
from urllib.parse import unquote
here=Path(__file__).resolve().parent
pr='71d1434ee1adb136a222476f9705aea89a46a0d6'
wr='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
sr='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def sha(b):return hashlib.sha256(b).hexdigest()
def git(repo,*args):return subprocess.check_output(['git','-C',repo,*args])
def read(repo,rev,name):return git(repo,'show',rev+':'+name).decode('utf-8-sig')
def table(s):return list(csv.DictReader(io.StringIO(s)))
def norm(s):return ''.join(c for c in s if c.isalnum()).casefold()
def check(book,north,mirror,story,pub,private=None):
 def local(name,d):
  b=(here/name).read_bytes()
  assert sha(b)==d
  return table(b.decode('utf-8-sig'))
 def public(name):return read(pub,pr,'sources/cloud/'+name)
 def records(name):return table(public(name+'.csv'))
 def ms(k):return norm(public('text/'+k+'/manuscript.txt'))
 def idx(rows):
  result={r['编号']:r for r in rows}
  assert len(result)==len(rows)
  return result
 def earlier(n,d):
  f=pub/'sources/cloud'/f'check-rights-{n}.py'
  assert sha(f.read_bytes())==d
  return runpy.run_path(str(f))
 @lru_cache(None)
 def page(title):return read(book,wr,'data/wikitext/'+title+'.txt').splitlines()
 @lru_cache(None)
 def n(i):return read(north,nr,f'content/beichao/{i}.md').splitlines()
 @lru_cache(None)
 def m(i):return read(mirror,sr,f'content/9025/{i:06}.md').splitlines()
 def select(t,seq):return [t[int(i)-1]for i in seq.split(',')]
 add=idx(local('rights-104.csv','733ef5f090cd6ae5fd251e7f8e5c51371b74702caa06521eaabb719296892188'))
 names=local('rights-names-104.csv','f5373e9d1e670fed5c5204e2bdfe0aa0a9899c9ee62157cf57c286611ba8b9ee')
 cases=local('replies-104.csv','779924dfa76a9bf46127e9457723a5f6b10c17676a2b2da65d0b087cad917883')
 ready=idx(records('ready'));full=idx(records('text/index'));scope=idx(records('scope-103'))
 prod=idx(table(read(pub,pr,'production/list.csv')))
 assert set(ready)=={k for k,x in prod.items()if x['可开始制作']=='是'}=={x['编号']for x in records('catalog')if x['分类']=='A'}
 assert len(ready)==831 and len(full)==760 and full.keys()<=ready.keys()
 assert len(scope)==62 and len(add)==9 and set(ready)-set(full)-set(scope)==set(add)
 assert set(add)=={x['编号']for x in records('review-103')if x['分类']=='A'}
 ranges=records('ranges-103')
 for k,x in (scope|add).items():
  assert ready[k]['存本SHA256']==x['选本SHA256']and x['非空白字符']==ready[k]['非空白字符']
  assert x['作品']==ready[k]['作品'] and x['署名']==ready[k]['署名']
  if k in add:
   anchors=[r['来源'].split('#')[-1] for r in ranges if r['分区']=='选本' and k==r['编号']]
   assert '、'.join(anchors)==x['原选段行号'] and len(anchors)==int(x['正文分件'])
   title=unquote(x['来源'].split('/')[-1][:-4]);t=page(title)
   if k=='S0870':assert x['署名']in n(667372)[21]
   else:assert any(x['署名']in s for s in t[:12])
   if 'tieba.baidu.com'in x['关联帖']:assert x['关联帖'].split('/')[-1]in t[10]
 for group,parts,chars in [(add,14,6233),(scope|add,194,270473)]:
  assert sum(int(x['正文分件'])for x in group.values())==parts
  assert sum(int(x['非空白字符'])for x in group.values())==chars
 print('第103批末831项。760项公开选本，71项、194件仅书目，其中新增9项14件。')
 t=page('王洛宾同志1636年新春讲话暨1636年工作部署会议报告')
 assert all(y in t[i-1]for i,y in [(7,'hero2468'),(10,'金正恩大将满赛'),(16,'hero3468')])
 t=page('元老的养子')
 assert all(y in t[i-1]for i,y in [(10,'金正恩大将满赛'),(14,'hero3468'),(15,'jindajiang'),(15,'金大酱')])
 assert 'hero2468'in n(683741)[9]and 'hero2468'in n(683741)[21] and '贴吧'in n(683741)[23]
 assert '版权'in n(4199)[4695]and '交涉'in n(4199)[4695]
 src={x['原序']:x['页题']for x in records('rescreen-103')}
 assert len(src)==124
 for x in cases:
  k=x['原序'];u=x['来源'];by=x['署名']
  if x['对照行']:
   number=int(u.split('/')[-1].split('.')[0]);v=n(number);z=m(number)
   assert str(number)in ''.join(page(src[k])[:32])
   assert by in z[int(x['对照署名行'])-1]
   assert list(map(norm,select(v,x['取证行'])))==list(map(norm,select(z,x['对照行'])))
  else:v=page(src[k])
  assert by in v[int(x['署名行'])-1]
  lines=select(v,x['取证行'])
  assert sha(('\n'.join(lines)+'\n').encode())==x['取证段SHA256']
  key=x['定位简称'].split()[0]
  if key in ('N0074','N0078','2390-01'):assert all(norm(l)in ms(key)for l in lines)
 assert n(4199)[14255].endswith(n(4199)[14387])
 orig=page('秘密档案')[385]
 assert len(orig)==299 and orig.replace('囯','国').replace('......','。。。')[:201]+orig.replace('囯','国').replace('......','。。。')[202:]==n(4199)[14387]
 assert '部'==orig[204] and all('那年的大搜捕'in s for s in select(page(src['158']),'142,144'))
 assert 'XXX'in page(src['28'])[1112] and '规划民'in page(src['853'])[142]
 print('13处回帖和分题证据、分署、异名及版本关系复核通过。')
 if private:
  helper=earlier(103,'0212f80b3d3ed018676327af330ea463a241cfe3c7af5f9700749d6447c4a67a')
  manuscripts={}
  for k,x in (scope|add).items():
   raw=(private/'cloud'/x.get('核稿批次','103')/k/'02 整理正文.txt').read_bytes()
   assert sha(raw)==x['选本SHA256']
   if k in add:manuscripts[k]=raw.decode('utf-8-sig')
  assert not helper['cross'](manuscripts,[(book,helper['lr'],'content'),(mirror,sr,'content'),(story,helper['tr'],'同人作品')])
  print('71项选本指纹及新增9项对1933份文档的抽样检索复验通过。')
 if '--byline'in sys.argv:
  helper=earlier(100,'b5f01390a8fa6f4340acae12fcd3cc698e55c7ca49dafc0a8edd11b8b9e9b181')
  assert len(names)==10 and list(helper['inspect'](north,[x['署名']for x in names]))==[list(x.values())for x in names]
  print('10个检索名发文摘要复验通过。')
if __name__=='__main__':
 args=[Path(p)for p in sys.argv[1:]if p!='--byline']
 if len(args) not in (5,6)or not __debug__:raise SystemExit('python3 -B check-rights-104.py 原书库 北朝库 同源镜像 lgqm_story 补遗库 [授权存档] [--byline]')
 check(*args)
