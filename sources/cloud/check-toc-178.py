"""依据第177批原目录补出处并核验。仅 --write 写入目录和对应 SHA256SUMS。"""
import csv,hashlib,html,io,re,subprocess,unicodedata,argparse
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import unquote
if not __debug__:raise SystemExit('请启用断言')
ROOT=Path(__file__).resolve().parent
BASE='b6c3ebee7af05dd8ef3d1cd0809de3c6d8d8b9e1'
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def norm(s):
 s=html.unescape(re.sub(r'<[^>\n]{1,800}>','',s))
 return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def git(p,c,f):return subprocess.check_output(['git','-C',str(p),'show',c+':'+f])
def main(pub,original=None,north=None,srcdir=None,write=False,check=False):
 cloud=pub/'sources/cloud'
 def old(file):return git(pub,BASE,'sources/cloud/'+file)
 scope={r['编号']:r for r in rows(old('scope-176.csv'))}
 opened={r['编号']for r in rows(old('text/index.csv'))}
 assert len(scope)==125 and len(opened)==760 and scope.keys()=={r['编号']for r in rows(old('ready.csv'))}-opened
 witness,=[r for r in rows(old('witness-177.csv'))if r['编号']=='2171']
 if srcdir:
  snapshot=(srcdir/'idx788.tmp').read_bytes()
  assert sha(snapshot)in witness.values()
  body=['']+[html.unescape(re.sub('<[^>]+>','',l))for l in snapshot.decode().splitlines()]
  assert '元老的养子》版权归'in body[463] and '金正恩大将满赛'in body[466] and scope['S0866']['署名']=='金正恩大将满赛'
  assert 'hero3468'in body[467] and 'CC BY-SA 3.0'in body[774] and '未经特别声明'in body[774]
 data=(ROOT/'toc-178.csv').read_bytes()
 assert sha(data)=='35da977e687ec63b73d71f622788786837dabd34759a00182dba1e596dc03aa1'
 a=rows(data);groups=defaultdict(list);refs={};plans={}
 for tag in ['042','043']:
  for r in rows(old('anchors-'+tag+'.csv')):
   if r['类别']=='分章':refs[tag,r['编号'],r['顺序']]=r
 for r in a:groups[r['编号']].append(r)
 assert len(a)==186 and len(groups)==70 and len({(x['编号'],x['顺序'])for x in a})==186
 cache={}
 for k,changes in groups.items():
  prefix='text/'+k+'/';directory=cloud/prefix
  doc=old(prefix+'README.md');sums=old(prefix+'SHA256SUMS')
  lines=doc.decode().splitlines(keepends=True)
  for r in changes:
   tag,n=r['依据批次'],r['顺序']
   f='chapters/%03d.txt'%int(n)
   part=(directory/f).read_bytes()
   assert sha(part)==r['分件SHA256'] and (sha(part)+'  '+f)in sums.decode().splitlines()
   u=r['增补行段'];label=r['标签'];v=r['旧入口']
   if tag!='178':
    q=refs[tag,k,n]
    assert q['固定行段']==u and q['行段SHA256']==r['行段SHA256']and q['原件SHA256']==sha(part)
   m=re.fullmatch(r'https://github.com/lzjluzijie/(lgqm|beichao)/blob/([a-f0-9]{40})/(.+)#L(\d+)-L(\d+)',u)
   assert m,u
   repo,commit,path,left,right=m.groups();start,end=int(left),int(right)
   root=original if repo=='lgqm'else north
   if root:
    key=(repo,commit,path)
    if key not in cache:cache[key]=git(root,commit,unquote(path)).decode().splitlines()
    z=cache[key];assert 1<=start<=end<=len(z)
    chunk='\n'.join(z[start-1:end])+'\n'
    assert sha(chunk.encode())==r['行段SHA256']
    if tag=='178':
     text=norm(part.decode());src=norm(chunk)
     if k=='2592':
      assert '表情生动泰瑞尔' in z[145] and '表情生动泰瑞尔' in z[163]
      assert text[11:72]==norm(z[149]) and text[72:]==norm(z[165]+z[167])
     elif k=='2181':
      assert len(src)==1598 and text.startswith(src)
     else:
      assert sum(x.size for x in SequenceMatcher(None,text,src,autojunk=False).get_matching_blocks())==len(text)
   idx,=[j for j,l in enumerate(lines)if '('+f+')' in l]
   ref='[原文](<'+v+'>)'
   assert lines[idx].count(ref)==1 and u not in lines[idx]
   link='['+label+'](<'+u+'>)'
   lines[idx]=lines[idx].replace(ref,(link+' · '+ref)if label=='补前段'else(ref+' · '+link))
  new=''.join(lines).encode()
  mark=(sha(doc)+'  README.md').encode();assert sums.count(mark)==1
  newsums=sums.replace(mark,(sha(new)+'  README.md').encode())
  for fname,prior,target in [('README.md',doc,new),('SHA256SUMS',sums,newsums)]:
   dest=directory/fname;now=dest.read_bytes()
   assert now in (prior,target),f'发现其他改动，停止写入 {dest}'
   if now!=target:plans[dest]=target
 if write:
  for path,new in plans.items():path.write_bytes(new)
  assert all(path.read_bytes()==b for path,b in plans.items())
 if check:assert not plans,'还有未应用的补链'
 print(f'第178批核合70册186处分件来源，补链接涉及 {len(plans)} 个文件。', '已写入'if write else '只读')
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for arg in ('pub','--original','--north','--srcdir'):p.add_argument(arg,type=Path)
 flag=p.add_mutually_exclusive_group()
 for arg in ('--write','--check'):flag.add_argument(arg,action='store_true')
 main(**vars(p.parse_args()))
