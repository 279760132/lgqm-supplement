"""第137批澄迈段分章、原发文及标点复验。只读，不联网。"""
import argparse,csv,difflib,gzip,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请勿使用 -O')
PR='3159427d24108d00b60cd2b9bc60a60b7dd05314'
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
PARTS=[(738, 742, 822, 779, 859, 708), (826, 830, 870, 861, 901, 796), (874, 878, 940, 903, 965, 844), (950, 954, 1004, 967, 1017, 920), (1008, 1012, 1130, 1019, 1143, 978), (1140, 1142, 1142, 1145, 1195, 0)]
POSTS={(724328, 10): (10749224, '表情生动泰瑞尔', '2017-10-27 17:10:04', [], 'aead815ee3c472243d7ea4261b310b6046e6966fbea5ae9c100f537c75a3e654'), (724328, 640): (10780235, '表情生动泰瑞尔', '2017-11-5 10:53:52', [], '8ee3fb1ff8278d56c5acf84e09349fc9202ccf09fe2b3976efae54851bbb102f'), (724328, 738): (10786409, '表情生动泰瑞尔', '2017-11-6 21:33:52', [], '18e8b6dea313eba04aea28b7360bb419ad17fb758f6a07455b6c75a875e3156c'), (724328, 826): (10786449, '表情生动泰瑞尔', '2017-11-6 21:45:40', [], '6d3df1bea92818bebfa834bf494fd53e8f425c6c2fded18f704127949c1fbf1f'), (724328, 874): (10786531, '表情生动泰瑞尔', '2017-11-6 22:04:43', [], '6c8fb3d4f70fd4303205c3a5a78a11d67117829287e16cd5481e14df9d05411f'), (724328, 944): (10793821, '表情生动泰瑞尔', '2017-11-8 16:16:15', [], 'ae6f420ce803e0a5cf6cc1b462a9cd1717032600bcefcd94ff7f0cd9623eb0ed'), (724328, 950): (10803502, '表情生动泰瑞尔', '2017-11-10 21:50:08', [], 'a7916586d3b0a75e19d7e3a030a83831c1fc754704646881b7a2e4630823488f'), (724328, 1008): (10803559, '表情生动泰瑞尔', '2017-11-10 22:10:20', [], '12ecf201d96b36df2b24f2fcaa7830ab14688ec82406b6dda952db6836ea308e'), (724328, 1134): (10803573, '表情生动泰瑞尔', '2017-11-10 22:14:32', [], '458ba3668dd3a72e1f693ad19f9e7703661484354078712c735ea2a9b62a3b9e'), (724328, 1140): (10803653, '表情生动泰瑞尔', '2017-11-10 22:41:14', [], '2a976736619bb8962ea5b607516396e1d327d7416db5589c0cdbc4590ec65fb7'), (724328, 1146): (10803715, '表情生动泰瑞尔', '2017-11-10 23:05:16', [], '040d75b45587b99b7b15ce9c0d571c77fe8f4e785cd697dbe4996e2f34df75a9'), (724328, 5278): (11187972, '表情生动泰瑞尔', '2018-2-6 12:29:59', [], '29c668d4525fe50d9db86ff606eea604a85972fe6d4a763b4800946cca7a0bca'), (724328, 5448): (11307646, '表情生动泰瑞尔', '2018-3-5 20:10:53', [], '8ff6a18d64c75f5946a74ef769339866105b63dde29397ca3c2889816fb360fe')}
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
     assert compact(''.join(rawtexts[pid])) in compact(txt)
 assert hs.hexdigest()==RAW and found==expected
def compact(s):return ''.join(s.split())
def check(args):
 def old(p):return {r['编号']:r for r in csv.DictReader(io.StringIO(git(args.pub,PR,p)))}
 prod=old('production/list.csv');cat=old('sources/cloud/catalog.csv')
 ready=old('sources/cloud/ready.csv');scope=old('sources/cloud/scope-133.csv');online=old('sources/cloud/text/index.csv')
 assert len(scope)==104 and scope.keys()==ready.keys()-online.keys()
 for k,r in scope.items():
  assert r['选本SHA256']==ready[k]['存本SHA256']and prod[k]['可开始制作']=='是' and prod[k]['版本指纹']and r['选本SHA256'].startswith(prod[k]['版本指纹'])
 assert 'N0004-13'not in prod and '番外'in prod['N0004']['底稿范围'] and '第五十五'in prod['N0004-55']['底稿范围']
 t=git(args.north,NR,'content/beichao/724328.md').splitlines()
 for (n,i),(pid,w,stamp,refs,f)in POSTS.items():assert t[i-1]==f'{w} 于 {stamp} 发表了：'
 assert [j for j,x in enumerate(t,1)if re.search('版权|转载|授权|收录',x)]==[888,1126]
 assert '改编'in t[945] and '澄迈'in t[1107] and '战后'in t[1141]and '十九'in t[1147]
 if args.mirror:z=git(args.mirror,SR,'content/9025/724328.md').splitlines()
 if args.private:
  p,=list((args.private/'library').glob('*/续补/N0004 */04 主线待补.txt'))
  assert sha(p.read_bytes())=='b5840da6153cf1a578a5b01bf31b47d45fe19e95a69d0f51787d0118f84d117a'
  u=p.read_text(encoding='utf8').splitlines()
  p=args.private/'cloud/132/S0378-01/原件/首篇.txt'
  assert sha(p.read_bytes())=='0e81cb06ecaff15c6fbbba156e6096c808c817bfd05734079520b5d4d9cd42bd'
  assert not re.search('版权|转载|授权|独家',p.read_text(encoding='utf8'))
 slices=[];rawtexts={}
 for pos,(i,a,b,l,r,m)in enumerate(PARTS,1):
  block=t[a-1:b]if pos!=6 else [t[1141].split('编辑',1)[1].strip()]
  rawtexts[POSTS[724328,i][0]]=block
  if args.mirror:
   m=m or 1108
   assert compact(''.join(t[a-1:b]))==compact(''.join(z[m-1:m+b-a]))
  if args.private:assert compact(''.join(u[l-1:r]))==compact(''.join(block))
  if args.drafts:assert (args.drafts/'对照'/f'{pos:03}.txt').read_bytes()==pack(t[i-1:b])
  slices.append(pack(block+(['']if pos<6 else[])))
 src=b''.join(slices)
 assert size(src)==12995 and sha(src)=='f5d15f390e85bf9e9b2f5959b07dbdbcd3a6d1eff4b3c5660bf42932591fe2a7'
 if args.drafts:
  d=args.drafts
  assert (d/'00 存本.txt').read_bytes()==src
  full=(d/'02 整理正文.txt').read_bytes()
  assert sha(full)=='9500de793bb1cb85109d7a728267d8c039720a2a469a7cc6df170b59a2b513e5'and size(full)==12998
  assert compact(re.sub('[“”]','',src.decode()))==compact(re.sub('[“”]','',full.decode()))
  assert re.sub('[^“”]','',full.decode())=='“”'*full.decode().count('“')
  pieces=[p.read_bytes()for p in sorted((d/'分章').glob('*.txt'))]
  assert len(pieces)==6 and b''.join(pieces)==full
  assert [p.read_bytes()for p in sorted((d/'附录').glob('*.txt'))]==[pack([t[j-1]])for j in (14,946,1136)]
  with (d/'目录.csv').open(encoding='utf-8-sig')as f:rows=list(csv.DictReader(f))
  assert len(rows)==6;start=1
  for p,q,part in zip(pieces,rows,PARTS):
   end=start+len(p.splitlines())-1
   assert (int(q['起行']),int(q['止行']))==(start,end)
   assert int(q['非空白字符'])==size(p)and sha(p)==q['SHA256']
   assert q['来源'].endswith(f'724328.md#L{part[1]}-L{part[2]}')
   start=end+1
  with (d/'对照/引号校记.csv').open(encoding='utf-8-sig')as f:ed=list(csv.DictReader(f))
  assert [int(q['旧行'])for q in ed]==[843,909,953,1011,1029,1049,1061,1107,1139,1165]
  for q in ed:
   if args.private:assert ' '.join(u[int(q['旧行'])-1].split())==q['原句']
   assert q['校读']in full.decode()
   assert re.sub('[“”]','',q['原句'])==re.sub('[“”]','',q['校读'])
 if args.archive:rawcheck(args.archive,rawtexts)
 print('104项公开范围和六章来源通过。已核参数',*[k for k,v in vars(args).items()if v])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('pub','north','--mirror','--private','--drafts','--archive'):p.add_argument(k,type=Path)
 check(p.parse_args())
