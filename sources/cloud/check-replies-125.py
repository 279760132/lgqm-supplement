"""第125批三份分取本逐项复核。只读本地历史库，可选原发帖归档。"""
from pathlib import Path
import argparse,subprocess,csv,io,json,re,gzip,html,difflib,hashlib,unicodedata
if not __debug__:raise SystemExit('请勿使用 -O')
PR='f69b20bccbc73d7c3b8bc80e777605636ef9942d'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
SR='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
HR='8f230206025d0cdf9686bd2cbf62e90e3984727a'
RAW='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
def git(repo,ref,p):return subprocess.check_output(['git','-C',repo,'show',ref+':'+p]).decode('utf-8-sig')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold()if c.isalnum())
def pack(lines):return ('\n'.join(lines)+'\n').encode()
def size(b):return len(''.join(b.decode().split()))
def overlap(a,b):return difflib.SequenceMatcher(None,norm(a),norm(b),autojunk=False).find_longest_match().size
# 主题、题署行、全篇首尾、两个镜像起行、主读行段、附录行段、正文非空白及SHA-256
W={
'S0889':(110358,70,72,72,72,84,[(72,72)],[(98,98)],136,'62d8718c5b43a733290c55287b6214fad5a2846eb272bb563367cd92dda6a8fd'),
'S0890':(74770,636,640,658,574,980,[(640,642),(652,654),(656,658)],[(638,638),(644,646),(648,650)],115,'a74ea7a1453571d710f7d3025ba87e917b27102146b45055742d044a6a2f82c3'),
'S0891':(563358,34,36,40,36,41,[(36,40)],[(100,100)],220,'321a9bf44be32d43cbbe6a3ae8f060a1b21134f66a49cb0707360ea3c8434044')}
# (主题、题署行) 对应 (发文编号、署名、时间、引文发文编号、内容散列)。
POSTS={(74770, 10): (1647449, '不食美麦闻一多', '2012-10-16 13:11:19', [], 'df49e7c9aea285a830d605e261b5225988221872748a2a3b3e28febbe43c7344'),
 (74770, 636): (1648387, 'WERGO', '2012-10-16 16:33:37', [], '44c25326dca111c3d04364232c1606bf0cae37d03a26cdd8da8546a10cadec9f'),
 (74770, 692): (1649213, '传福音者', '2012-10-16 19:25:50', [], '070d3affe2d9a24ea3adb6c3acad5652f827a3c93cb1dd5ed75d7f92bc3d01ef'),
 (74770, 904): (1653595, '越骑校尉', '2012-10-17 13:10:56', [], 'd7b9946b590e57073294b9b92487366703bf7032d3099073f88f1669940d6dde'),
 (74770, 1006): (1661175, 'dby250', '2012-10-18 19:12:20', [], '24ce11dd4e798d5646c2a437420758f09f90377e3c2fb0fe22bb220e11de3dfe'),
 (110358, 10): (2954742, '章草', '2013-4-1 07:15:49', [], 'd92cbf7c8521ad4c36da346858c51f5d3f297e13cea64b17c7020b21a1904dd3'),
 (110358, 70): (2969781, '苏小头', '2013-4-3 19:54:31', [], 'fafbd6079e5f8f96d9ce4a506aeafb3a1a5e1026cf1783f6dd5d525a86f724a7'),
 (110358, 76): (2971165, '熊猫潘', '2013-4-3 23:40:12', [2969781], 'e2b2397a1f4367e4814da99e93b8a39f20dae26b19ca5728328ffb777b2e422a'),
 (110358, 90): (2971326, '苏小头', '2013-4-4 00:19:00', [2971165], '108c7d87be8800604bacda2aec9299f3dee3261d2a06da76a931523e23747240'),
 (563358, 10): (6099037, 'Nevermore', '2014-10-2 16:51:54', [], '8dd7abb15bb9d26e049603c19dfd287ae79c96482e6cc88e05d93e54c5cc6b43'),
 (563358, 22): (6099355, '原子光谱', '2014-10-2 18:06:45', [], '97115050d891a7e1eda9df800f8254751ffd2f62ed4bfe8b9c893b772804cd49'),
 (563358, 34): (6099952, 'liutom2', '2014-10-2 20:07:06', [], 'afbd858125296531b12f2de75cdc2453391cfb99f7d78b25f79c5cfcf026f131'),
 (563358, 92): (6104388, 'liutom2', '2014-10-3 21:08:05', [6104368], 'd208a861c8bf4f6da2eaf31e7bdbfb8554538094fcc68812ae781e04408f200c'),
 (563358, 104): (6104393, 'liutom2', '2014-10-3 21:10:42', [6104368], 'd208a861c8bf4f6da2eaf31e7bdbfb8554538094fcc68812ae781e04408f200c')}
def check(args):
 def old(p):return {r['编号']:r for r in csv.DictReader(io.StringIO(git(args.pub,PR,p)))}
 prod=old('production/list.csv');cat=old('sources/cloud/catalog.csv')
 assert not set(W)&(prod.keys()|cat.keys())
 assert all(prod[k]['已生成音频']=='是' for k in ('S0785','2854','2033'))
 assert prod['S0783']['已生成音频']=='未见'
 docs={n:git(args.north,NR,f'content/beichao/{n}.md').splitlines()for n,i in POSTS}
 for (n,i),(pid,name,stamp,refs,f)in POSTS.items():assert docs[n][i-1]==f'{name} 于 {stamp} 发表了：'
 assert '完结'in docs[110358][71]and '年龄'in docs[110358][97]
 assert all('苏联'in docs[74770][j-1]for j in (694,906))
 assert '澳宋'in docs[74770][647] and '临高'in docs[74770][637]
 t=docs[563358];assert t[99]==t[111] and '执委会'in t[73] and '生活秘书'in t[99]
 rawtexts={};main={}
 for k,(n,i,l,r,m,o,pcs,access,num,fp)in W.items():
  t=docs[n];body=t[l-1:r]
  rawtexts[POSTS[n,i][0]]=t[i:r]
  if args.mirror:
   z=git(args.mirror,SR,f'content/9025/{n:06d}.md').splitlines()[m-1:m+r-l]
   assert [x.replace(' ','')for x in z]==[x.replace(' ','')for x in body]
   if k=='S0891':assert sum(x.count(' ')for x in z)==8
   else:assert z==body
  if args.book:
   z=git(args.book,HR,f'hugo/content/9025/{n:06d}.md').splitlines()[o-1:o+r-l]
   assert [x.rstrip()for x in z]==body
  cuts=[pack(t[a-1:b]+(['']if j<len(pcs)else[]))for j,(a,b)in enumerate(pcs,1)]
  aux=[pack(t[a-1:b])for a,b in access]
  b=b''.join(cuts)
  assert size(b)==num and sha(b)==fp
  main[k]=b.decode()
  if args.drafts:
   d=args.drafts/k
   assert (d/'00 存本.txt').read_bytes()==pack(t[i-1:r])
   assert (d/'02 整理正文.txt').read_bytes()==b
   assert fp in (d/'来源与校记.md').read_text(encoding='utf-8')
   for folder,p in [('分章',cuts),('附录',aux)]:
    assert [x.read_bytes()for x in sorted((d/folder).glob('*.txt'))]==p
 if args.private:
  def other(batch,key):
   b=(args.private/'cloud'/batch/key/'02 整理正文.txt').read_bytes()
   assert sha(b)==cat[key]['存本SHA256']
   return b.decode()
  assert overlap(main['S0889'],other('033','S0671'))==5
  assert overlap(main['S0891'],other('050','2033'))==4
  for batch,key,num in [('023','2854',3),('023','S0785',2),('110','S0883',2),('110','S0884',2),('058','S0783',5)]:
   assert overlap(main['S0890'],other(batch,key))==num
  q=other('058','S0783').splitlines()
  assert overlap(''.join(docs[74770][643:646]),''.join(q[470:473]))==14
  assert overlap(''.join(docs[74770][647:650]),''.join(q[2072:2075]))==6
 if args.archive:
  rawtexts[2971326]=[docs[110358][97]]
  expected={pid:(n,stamp,refs,fp)for(n,i),(pid,name,stamp,refs,fp)in POSTS.items()}
  found={};hs=hashlib.sha256()
  with gzip.open(args.archive,'rb')as f:
   for b in f:
    hs.update(b)
    if not any(str(n).encode()in b for n in docs):continue
    d=json.loads(b);n=int(d['tid'])
    if n not in docs:continue
    for p in d['posts']:
     pid=int(p['pid'])
     if pid not in expected:continue
     x=p['content'];assert pid not in found
     refs=[int(m)for m in re.findall(r'(?i)(?<![a-z])pid=(\d+)',html.unescape(x))]
     found[pid]=(n,p['post_time'],refs,sha(x.encode()))
     if pid in rawtexts:
      txt=html.unescape(re.sub('<[^>]+>','',re.sub(r'(?is)<blockquote\b.*?</blockquote>','',x)))
      assert ''.join(txt.split())==''.join(''.join(rawtexts[pid]).split())
  assert hs.hexdigest()==RAW and found==expected
 print('北朝三篇，5件正文471字、5件附录。可选核查通过项',*[k for k,v in vars(args).items()if v])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('pub','north','--book','--mirror','--private','--drafts','--archive'):p.add_argument(k,type=Path)
 check(p.parse_args())
