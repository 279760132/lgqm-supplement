"""第128批两篇选本和许可定位。只读，不联网。"""
import argparse,csv,difflib,gzip,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请勿使用 -O')
PR='efe488ed64f90297fa7ba0fd9c3ed9ce09ad6904'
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
W={
'S0892':(547482,250,254,278,230,350,[(252,252),(304,304),(332,332),(368,370),(448,450)],637,'808aa3573a39792bb44eba73de43040056a933323ef54b21ee6099cf6a351727'),
'S0893':(546182,228,238,238,212,333,[(236,236)],195,'450828acdb38a4f0597f08aa890454f4834a5567dc2b5bd5ed768c6dc8126fca')}
# 主题、题署行对应发文编号、署名、时间、回引号、原内容字段SHA-256。
POSTS={(546182, 184): (5594087, 'barbarrossa', '2014-6-12 08:28:51', [5593926], '5e3a63f61856143ea5eae0b9de9690a5d5ffe15be829228a0531e64b9338751f'),
 (546182, 198): (5594090, '紫樱花灬沫兮', '2014-6-12 08:29:40', [5594087], '2b621195759f420e0d2b56bfcff7565e643b6808f93d58a0d23fe1473ae5576a'),
 (546182, 228): (5594904, '紫樱花灬沫兮', '2014-6-12 11:01:29', [5594087], '3031a4ed91d2b363b0e3b07183dedc06b3ffe495db4b0d914cffd2bef45d5a1a'),
 (546182, 258): (5595518, 'liutom2', '2014-6-12 20:58:40', [5594904], 'a62e0aa48d04bfb6746ef17e8c6888973267321cdb2baf5a05798c684252cb8e'),
 (547482, 236): (5635637, '冰璃', '2014-6-21 12:42:23', [], '9f29d5c4ef80a60a135836178dce509e115d33adb3d8ac450affe8a274614e24'),
 (547482, 250): (5636401, '以一敌七', '2014-6-21 16:00:15', [], '0360b60ac23f286579d0023d887a6c3dfb827402fc749db85cb7107709d99f53'),
 (547482, 282): (5636468, '604', '2014-6-21 16:15:25', [], '9e3c4f8cc352f90fbe503e93d1837a347b75bdfef7b26fa082e894e3e5b85ca4'),
 (547482, 296): (5636495, '以一敌七', '2014-6-21 16:21:23', [5636468], '5d4bdb99cb2676f374b847b3705eb121227eba7588f93508eb9544a17a1a94ca'),
 (547482, 322): (5636876, '以一敌七', '2014-6-21 17:46:13', [5636505], '9a813c8c341d9783601576e0e214926654d7adef36f07d538959d013d836f399'),
 (547482, 356): (5637100, '以一敌七', '2014-6-21 18:40:50', [5636972], 'a13454fd2dd5f05b6262fecf6ef127076e20a5efb97bbd3bbea62ec2c4e04b3a'),
 (547482, 446): (5637900, '以一敌七', '2014-6-21 21:37:20', [], '7cc3909835ed4a86084f742b576bc32cd7ee85eb3db864b5df5a85675b6e62ff'),
 (552697, 3448): (8169745, 'xuelindiao', '2016-3-17 16:21:34', [], '67ac2cad95fd5322d7b6082b5cb779d2d291e8d64b39937a5dc0aa785fc5a13e'),
 (552697, 3454): (8170617, '波尔布特', '2016-3-17 20:50:08', [], '3ae85c19c3e11910ab9f25f8606cc166a6ae660f5afb66013fcd419395d6891e'),
 (714685, 10): (10438524, '夏秋', '2017-8-17 21:50:54', [], 'a829e27afecfeda465553f5c17d239c0a405f1ee6e96f0cce93387676f05d6eb'),
 (716499, 452): (10576222, 'xuelindiao', '2017-9-15 21:21:39', [], 'c32c5a9e2a2d6eb8fcd5a430db20ac93adb55a3e732f61f5a45a5282f4ebfc0e'),
 (716499, 462): (10576574, '夏秋', '2017-9-15 23:06:14', [10576222], '48662f6212a03b682422cea23aa01dbc0a7b3c42ad5276d874b596bc11c74679'),
 (737303, 4506): (11321073, 'xuelindiao', '2018-3-8 20:19:20', [], '5579f42765acfd067b64836ee279b8eb5b779e2df82ab061a601b962cd5ee360'),
 (737303, 4518): (11321190, 'ian_958', '2018-3-8 20:44:18', [11321073], 'c02d7ac9d0be486686b038d35d7c50c73e1854ddd4a79a46c5b1f5cdb63fbf1e'),
 (751693, 2968): (11912891, '落日hartram', '2018-6-29 08:43:40', [11910883], '87776b3e56cb0c914fd6ac8a5e8e557c82b67a6c5568f2ea3a6a5e981b63d44b'),
 (751693, 2990): (11913632, 'bart', '2018-6-29 11:02:04', [11912891], '91467a4b84d7e3ff55afaf4397ff4773346ff811059dc92f563ec784a509d2a3'),
 (751693, 3002): (11913694, '落日hartram', '2018-6-29 11:17:59', [11913632], 'bc6302763b79561d842159644dfdad970ca29ea002c4f86f79147b4b5c46dc1d'),
 (751693, 3014): (11913789, '落日hartram', '2018-6-29 11:34:18', [11913632], '99035338edef5a480c0b7458d1430e9474175ea5cb78d47134c8f3df6208e10d')}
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
    if pid==5594904:assert 'N箭'in x and 'XX岁'in x and '援兵感到'in x
 assert hs.hexdigest()==RAW and found==expected
def check(args):
 def old(p):return {r['编号']:r for r in csv.DictReader(io.StringIO(git(args.pub,PR,p)))}
 prod=old('production/list.csv');cat=old('sources/cloud/catalog.csv')
 ready=old('sources/cloud/ready.csv');scope=old('sources/cloud/scope-125.csv')
 online=old('sources/cloud/text/index.csv')
 assert len(scope)==97 and scope.keys()==ready.keys()-online.keys()
 for k,r in scope.items():
  assert r['选本SHA256']==ready[k]['存本SHA256']and prod[k]['可开始制作']=='是' and prod[k]['版本指纹']and r['选本SHA256'].startswith(prod[k]['版本指纹'])
 assert not set(W)&(prod.keys()|cat.keys())
 assert all(prod[k]['已生成音频']=='是' for k in ('S0162','N0041','N0084','S0852'))
 docs={n:git(args.north,NR,f'content/beichao/{n}.md').splitlines()for n in {n for n,i in POSTS}}
 for (n,i),(pid,name,stamp,refs,f)in POSTS.items():assert docs[n][i-1]==f'{name} 于 {stamp} 发表了：'
 assert '公众号'in docs[737303][4513]and '欢迎转载，但请注明来源和作者'in docs[737303][4529]
 assert cat['S0777']['分类']=='D'and '第十三集'in cat['S0777']['选用范围']
 assert '转载到帖吧'in docs[714685][35]and 'WIKI'in docs[716499][453]and '没有问题'in docs[716499][469]
 assert 'WIKI'in docs[552697][3449]and '欢迎收录'in docs[552697][3459]and '670553'in cat['S0837']['来源']
 assert '允许我转载'in docs[751693][2997]and '无所谓'in docs[751693][3009]
 assert '751693'in cat['N0095']['来源']and 'N0095'not in scope
 t=docs[547482];assert '完璧书坊'in t[243]and '完壁书坊'in t[273]and '假乐'in t[253]and '电报'in t[275]and '下落'in t[277]
 t=docs[546182];assert 'N箭'in t[237]and 'XX岁'in t[237]and '援兵感到'in t[237]and 'N箭'in t[263] and '临高'in t[237]
 rawtexts={};main={}
 for k,(n,i,l,r,m,o,extra,num,fp)in W.items():
  t=docs[n];body=t[l-1:r];b=pack(body);aux=[pack(t[a-1:z])for a,z in extra]
  src=pack([t[i-1],'']+t[l-3:r])
  rawtexts[POSTS[n,i][0]]=t[l-3:r]
  if args.mirror:
   z=git(args.mirror,SR,f'content/9025/{n:06d}.md').splitlines()[m-1:m+r-l]
   assert [s.replace(' ','')for s in z]==[s.replace(' ','')for s in body]
   assert sum(s.count(' ')for s in z)-sum(s.count(' ')for s in body)==(2 if k=='S0892'else 4)
  if args.book:
   z=git(args.book,HR,f'hugo/content/9025/{n:06d}.md').splitlines()[o-1:o+r-l]
   assert [x.rstrip()for x in z]==body
  assert size(b)==num and sha(b)==fp
  main[k]=b.decode()
  if args.drafts:
   d=args.drafts/k
   assert (d/'00 存本.txt').read_bytes()==src
   assert (d/'02 整理正文.txt').read_bytes()==b
   assert fp in (d/'来源与校记.md').read_text(encoding='utf-8')
   for folder,p in [('分章',[b]),('附录',aux)]:
    assert [x.read_bytes()for x in sorted((d/folder).glob('*.txt'))]==p
   with (d/'目录.csv').open(encoding='utf-8-sig')as f:row,=list(csv.DictReader(f))
   assert row['编号']==k and row['SHA256']==fp and int(row['非空白字符'])==num
   assert row['来源'].endswith(f'/{n}.md#L{l}-L{r}')and (row['起行'],row['止行'])==('1',str(r-l+1))
 assert overlap(*main.values())==2
 assert overlap(main['S0892'],''.join(docs[547482][239:246]))==3
 assert overlap(main['S0893'],docs[546182][193])==3
 if args.private:
  for key,batch,expected in [('S0162','013/开工',(4,3)),('N0041','037',(3,2)),('N0084','058',(3,2)),('S0852','087',(2,2)),('2803','024',(4,4)),('2410','093',(3,4)),('S0885','111',(3,3)),('2758','015',(4,3)),('2552','016',(5,4)),('2343','032',(3,3)),('2235','',(4,3))]:
   if batch:
    f=args.private/'cloud'/batch/key/('整理正文.txt'if key=='S0162'else'02 整理正文.txt')
    b=f.read_bytes();assert sha(b)==cat[key]['存本SHA256'],key
   else:
    f,=list((args.private/'library').glob('*/核对/*/2235.txt'))
    b=f.read_bytes();assert sha(b)=='93cc6a6ce99008a6edf05401c977cf2427500a9e4ca7ade7f10d922316b10edf'
   assert tuple(overlap(x,b.decode())for x in main.values())==expected,key
 if args.archive:rawcheck(args.archive,rawtexts)
 print('97项范围、两篇832字及许可定位通过。可选核查完成项',*[k for k,v in vars(args).items()if v])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('pub','north','--book','--mirror','--private','--drafts','--archive'):p.add_argument(k,type=Path)
 check(p.parse_args())
