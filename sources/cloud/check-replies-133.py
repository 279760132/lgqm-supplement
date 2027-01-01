"""第133批两篇选本、异本与分件定位。只读，不联网。"""
import argparse,csv,difflib,gzip,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请勿使用 -O')
PR='f1cb87153ba057d566ec4c6d9f7566e421810f6c'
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
W={'S0894': (74770, 'Avo17000', '澳宋笑话四则（回帖选编拟题）', [(760, 762, 764), (838, 840, 866), (1086, 1088, 1092), (1106, 1108, 1118)], [(840, 846, '勋章'), (848, 852, '工作总结'), (1088, 1092, '电话'), (1116, 1118, '听证会')], [(762, 764, '随帖补话'), (854, 866, '国务卿名单'), (1108, 1114, '婴儿车异写')]), 'S0895': (594965, 'de9000', '元老院之怒（回帖拟题）', [(10, 12, 16)], [(16, 16, '元老院之怒（回帖拟题）')], [(12, 14, '作者引言'), (326, 328, '作者答门卫一节'), (470, 470, '作者提帖')])}
F={'S0894': (274, 'cb7df23ed3800f33602bcb026d9a06e7e20657d40e1a7ad7e6fa9e40e4d9d38d'), 'S0895': (246, '6ea06188c26095bf171313ff2bb6f583ccb33e20c05479680503834ec4581eb7')}
POS={760:(692,1133),838:(764,1232),1086:(1000,1544),1106:(1020,1566),10:(12,15)}
POSTS={(74770, 10): (1647449, '不食美麦闻一多', '2012-10-16 13:11:19', [], 'df49e7c9aea285a830d605e261b5225988221872748a2a3b3e28febbe43c7344'),
 (74770, 636): (1648387, 'WERGO', '2012-10-16 16:33:37', [], '44c25326dca111c3d04364232c1606bf0cae37d03a26cdd8da8546a10cadec9f'),
 (74770, 692): (1649213, '传福音者', '2012-10-16 19:25:50', [], '070d3affe2d9a24ea3adb6c3acad5652f827a3c93cb1dd5ed75d7f92bc3d01ef'),
 (74770, 760): (1650286, 'Avo17000', '2012-10-16 22:00:44', [], '0651ba152241df30e93ebda5717a04d99aac16bd9cbb4f1279fc21446539ede3'),
 (74770, 796): (1650547, 'nangi', '2012-10-16 22:28:27', [], '4fe0155ddafb6d4f241f3805f66483cc2a8eeeaab004a12701639d577d5d6bce'),
 (74770, 802): (1651389, '我是大鲨鱼', '2012-10-17 00:28:24', [], '441678ee76d16a34f066e4ce3dca87aa530b8d0906e99ed9fb4b1bfa0f9e24c8'),
 (74770, 838): (1652324, 'Avo17000', '2012-10-17 09:57:40', [], '9eafee5354bfe200b6b4f8ccd927596e18d7421d47d6c7d054155ab32d148366'),
 (74770, 904): (1653595, '越骑校尉', '2012-10-17 13:10:56', [], 'd7b9946b590e57073294b9b92487366703bf7032d3099073f88f1669940d6dde'),
 (74770, 1006): (1661175, 'dby250', '2012-10-18 19:12:20', [], '24ce11dd4e798d5646c2a437420758f09f90377e3c2fb0fe22bb220e11de3dfe'),
 (74770, 1066): (1661631, '拖拉机', '2012-10-18 20:47:18', [], 'eec0e19f815e618090e27eccf7ddc2f4c25300f6e509ed4507aa061b061614f5'),
 (74770, 1086): (1662567, 'Avo17000', '2012-10-18 23:29:55', [], '8389b190c2135cbc0ae2e2cf3e1eb77f9ec363975462c1795fbdaee60f8535dc'),
 (74770, 1096): (1663002, 'jimmy49033', '2012-10-19 01:55:27', [], 'cf1b28554226781cd6d35551e76c1265780d670ef8a9547e5ef0d2f1ab6c9370'),
 (74770, 1106): (1663076, 'Avo17000', '2012-10-19 03:48:36', [], '4b9f2e9e92f96c3796478d01ecbfc684898de504bd729a17d464be5d66cfc9a5'),
 (131131, 438): (3331652, 'Avo17000', '2013-5-30 22:52:40', [3331624], 'cd2b5e35dd8bad2ba7d218813a3296c9af8045c6305b597cc46c43d9eaaf9442'),
 (524876, 76): (5048673, 'mariner', '2014-1-4 12:32:06', [], 'f8ccbf904a9bd715a7f4dcb8d9be48cdd5e7ca11c7fc60a93d9735153646c998'),
 (594965, 10): (7025920, 'de9000', '2015-6-3 22:39:31', [], 'ce2c7fb48c8ef93414832e1949f03a549330b07f9560ff55d12831d9a2ee53d0'),
 (594965, 318): (7029215, 'de9000', '2015-6-4 15:55:25', [7029028], '09630f50ac9b18b8ff19730b6e198cb75e9f6b0ee2130d5e5d961d7459916080'),
 (594965, 468): (7128274, 'de9000', '2015-6-25 20:54:40', [], '7dee6b8d5077e3d272391e19745bcb65e403d439938ef1bcd43c0219821d8590')}
def rawcheck(path,rawtexts):
 expected={pid:(n,stamp,refs,fp)for(n,i),(pid,name,stamp,refs,fp)in POSTS.items()}
 found={};hs=hashlib.sha256();topics={n for n,i in POSTS}
 with gzip.open(path,'rb')as f:
  for b in f:
   hs.update(b)
   if not any(str(n).encode()in b for n in topics):continue
   d=json.loads(b);n=int(d['tid'])
   if n not in topics:continue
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
def check(args):
 def old(p):return {r['编号']:r for r in csv.DictReader(io.StringIO(git(args.pub,PR,p)))}
 prod=old('production/list.csv');cat=old('sources/cloud/catalog.csv')
 ready=old('sources/cloud/ready.csv');scope=old('sources/cloud/scope-130.csv');online=old('sources/cloud/text/index.csv')
 assert len(scope)==101 and scope.keys()==ready.keys()-online.keys()
 for k,r in scope.items():
  assert r['选本SHA256']==ready[k]['存本SHA256']and prod[k]['可开始制作']=='是' and prod[k]['版本指纹']and r['选本SHA256'].startswith(prod[k]['版本指纹'])
 assert not set(W)&(prod.keys()|cat.keys())
 assert all(prod[k]['已生成音频']=='是'for k in ('S0785','2854','N0043'))
 docs={n:git(args.north,NR,f'content/beichao/{n}.md').splitlines()for n in {n for n,i in POSTS}}
 for (n,i),(pid,w,stamp,refs,f)in POSTS.items():assert docs[n][i-1]==f'{w} 于 {stamp} 发表了：'
 t=docs[74770]
 assert '苏联'in t[693]and '苏联'in t[905]and '苏联'in t[1067]
 assert '马千足'in t[847]and '听证委员会'in t[1117]
 assert '笑话'in docs[131131][451]
 assert '赵慢熊'in docs[594965][15]and '元老院之怒'in docs[594965][15]
 srcs={};main={}
 def mirror(n,a,b,m,o):
  body=docs[n][a-1:b]
  if args.mirror:assert git(args.mirror,SR,f'content/9025/{n:06d}.md').splitlines()[m-1:m+b-a]==body
  if args.book:assert [x.rstrip()for x in git(args.book,HR,f'hugo/content/9025/{n:06d}.md').splitlines()[o-1:o+b-a]]==body
 mirror(524876,78,84,76,94)
 srcs[5048673]=docs[524876][77:84]
 for k,(n,w,name,posts,chap,extras)in W.items():
  t=docs[n];src=[]
  for j,(i,l,r)in enumerate(posts):
   assert POSTS[n,i][1]==w
   mirror(n,l,r,*POS[i])
   srcs[POSTS[n,i][0]]=t[l-1:r]
   if j:src+=['']
   src+=t[i-1:r]
  pcs=[pack(t[a-1:b]+(['']if j<len(chap)else[]))for j,(a,b,s)in enumerate(chap,1)]
  aux=[pack(t[a-1:b]) for a,b,s in extras];b=b''.join(pcs)
  assert (size(b),sha(b))==F[k];main[k]=b.decode()
  if args.drafts:
   d=args.drafts/k
   assert (d/'00 存本.txt').read_bytes()==pack(src)
   assert (d/'02 整理正文.txt').read_bytes()==b
   assert sha(b) in (d/'来源与校记.md').read_text(encoding='utf-8')
   for folder,p in [('分章',pcs),('附录',aux)]:
    assert [x.read_bytes()for x in sorted((d/folder).glob('*.txt'))]==p
   with (d/'目录.csv').open(encoding='utf-8-sig')as f:rows=list(csv.DictReader(f))
   assert len(rows)==len(chap);start=1
   for row,x,(a,b,z)in zip(rows,pcs,chap):
    assert row['编号']==k and row['SHA256']==sha(x) and int(row['非空白字符'])==size(x)
    end=start+len(x.splitlines())-1
    assert row['来源'].endswith(f'/{n}.md#L{a}-L{b}')and (int(row['起行']),int(row['止行']))==(start,end)
    start=end+1
 if args.private:
  def other(batch,key):
   b=(args.private/'cloud'/batch/key/'02 整理正文.txt').read_bytes()
   assert sha(b)==cat[key]['存本SHA256']
   return b.decode()
  for key,batch,expected in [('S0783','058',(7,4)),('S0785','023',(4,2)),('2854','023',(3,3)),('S0883','110',(2,3)),('S0884','110',(2,2)),('S0890','125',(3,3)),('N0043','024',(2,2)),('2594','054',(4,3))]:
   assert tuple(overlap(x,other(batch,key))for x in main.values())==expected,key
  t=docs[74770];old=other('058','S0783').splitlines()
  assert '婴儿车'in old[1990] and '婴儿车'in t[1107] and '长得'in old[2000] and '长得'in t[1113]
  clock=other('054','2594').splitlines()[216]
  assert '电池重'in clock and '电池重'in docs[524876][83]and overlap(clock,''.join(docs[524876][79:84]))==12
 if args.book:
  oldpage=git(args.book,'a4f7b3385a6ddd115abd1633f8e205a67c60076f','data/wikitext/在临高启明同人系列.txt')
  assert sha(oldpage.encode())=='2c8392691232e40e367a297e6bf06537392b75d47fc25d4ef75adaecc3cde5c5'
  lines=oldpage.splitlines()
  assert '版权声明'in lines[0]and '纪事本末'in lines[12]and '书友090822170836354'in lines[16]
  assert [i for i,x in enumerate(lines,1)if re.search('授权|转载|转帖|收录',x)]==[1045,1052]
  assert all('军事力量'in lines[i-1]for i in (1045,1052))
 if args.archive:rawcheck(args.archive,srcs)
 print('101项范围、两篇520字、5件正文和6件附录核对通过。已核参数',*[k for k,v in vars(args).items()if v])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('pub','north','--book','--mirror','--private','--drafts','--archive'):p.add_argument(k,type=Path)
 check(p.parse_args())
