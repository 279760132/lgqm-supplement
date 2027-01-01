"""S0897《黄岩蜜桔》来源、分件、异名及保留位置离线核验。只读，不下载或打印原文。"""
from pathlib import Path
import re,html,json,hashlib,io,subprocess,csv,argparse,unicodedata
if not __debug__:raise SystemExit('请勿以 -O 校验')
PR='5af1fed1ddce25c368c9c670df11728a23591437'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
K='S0897';TITLE='黄岩蜜桔';NAME='红的领巾';REV='16683'
PAGE='https://web.archive.org/web/20190814010126/http://lgqm.huijiwiki.com:80/wiki/%E9%BB%84%E5%B2%A9%E8%9C%9C%E6%A1%94'
URL='https://tieba.baidu.com/p/5277547577'
FP='aac56b9fd1c251ada8ad98ac7b6fdf41577bc34af9464e5293bd7d56208e7f3c'
HELD=[527,528,558,559,563,564]
JOIN={494:492,512:510,522:520,534:532,540:538,555:553}
PARTS=[(468,489,'秋日果园'),(491,514,'乡居与庄园'),(516,541,'秋猎与读书'),(543,566,'小地主与初雪')]
ANN=[('同人权属、题署与站点说明',[436,*range(439,449),639]),('作者自述、背景和文宣提示',[457,458,459,460]),('原作介绍与改编说明',[462,463]),('蜜桔注',[473]),('宗祠节日注',[495])]
def sha(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def norm(b):return ''.join(x for x in unicodedata.normalize('NFKC',b.decode('utf-8-sig')).casefold()if x.isalnum())
def pack(t):return ('\n'.join(t)+'\n').encode()
def clean(l):return html.unescape(re.sub('<[^>]*>','',l)).strip()
def table(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def pull(repo,ref,p):return subprocess.check_output(['git','-C',repo,'show',ref+':'+p])
def probe(src):
 b=(src/'idx968.tmp').read_bytes();assert sha(b)==FP
 s=b.decode();t=['']+s.splitlines();v=[clean(z)for z in t]
 info=json.loads((src/'idx968.json').read_bytes())['archived_snapshots']['closest']
 assert info['available']and info['timestamp']=='20190814010126'and info['url'].replace('http://web.','https://web.')==PAGE
 assert re.search(r'"wgRevisionId":\s*(\d+)',s)[1]==REV
 assert '版权归《临高启明》版权方和同人作者所有'in v[436] and '未经特别声明'in v[639]and 'CC BY-SA 3.0'in v[639]
 assert v[439].startswith(TITLE) and v[440].startswith(NAME)and '百度贴吧'in v[439]
 assert URL in t[444]and '改编自俄国作家蒲宁《安东诺夫卡苹果》'in v[444]
 assert v[445].startswith('完结') and all(v[i].startswith('2017-08-18')for i in (446,447))
 assert not re.search('转载|授权|禁止改编|允许发布|许可|有声书',''.join(v[455:567]))
 assert not re.search(r'<h[1-6]\b|<img\b',''.join(t[455:567]))
 assert not re.search(r'thread-973-|[?&]tid=973\b',s)
 nodes=sorted(set(n for _,a in ANN for n in a)|{n for n in range(468,567)if v[n]and n not in HELD})
 assert [i for i in range(455,567)if v[i]and i not in nodes]==HELD
 omitted=[[K,3 if n<540 else 4,n,1,len(v[n]),sha(v[n].encode()),'朗诵两行，待核朗读范围'if n<540 else'引唱，仅定位']for n in HELD]
 return [[n,sha(t[n].encode()),v[n]]for n in nodes],omitted
def build(rows):
 v={int(n):x for n,_,x in rows};assert len(rows)==len(v)
 assert '临高时空'in v[459] and '蒲宁'in v[457] and '安东诺夫卡苹果'in v[462]
 assert v[477][197:199]=='**'and v[492][279]=='①'and v[566].endswith('大明崇祯三七年')
 assert all(n not in v for n in HELD)
 assert [(n,z.count('“')-z.count('”'))for n,z in v.items()if z.count('“')!=z.count('”')]==[(541,1),(555,-1)]
 ann=[pack([v[i]for i in ns])for title,ns in ANN]
 parts=[];source=[];chapters=[];boundaries=[];start=1
 for j,(lo,hi,title)in enumerate(PARTS,1):
  ids=[n for n in range(lo,hi+1)if n in v and n not in (473,495)]
  lines=[];prev=0
  for n in ids:
   source.append(v[n])
   if n in JOIN:
    assert prev==JOIN[n];lines[-1]+=v[n]
   else:lines.append(v[n])
   prev=n
  b=('\n\n'.join(lines)+('\n\n'if j<len(PARTS)else'\n')).encode()
  end=start+len(b.splitlines())-1;parts.append(b)
  chapters.append([K,j,title,start,end,size(b),sha(b),PAGE])
  boundaries.append([K,'分章',j,title,','.join(map(str,ids)),size(b),sha(b)])
  start=end+1
 appendix=[]
 for j,((title,ns),b)in enumerate(zip(ANN,ann),1):
  appendix.append([K,j,title,size(b),sha(b),PAGE])
  boundaries.append([K,'附录',j,title,','.join(map(str,ns)),size(b),sha(b)])
 assert len(source)==len(set(source))
 assert set(int(n)for q in boundaries for n in q[4].split(','))==set(v)
 assert ''.join(source)==''.join(b''.join(parts).decode().splitlines())
 return pack(source),parts,ann,chapters,appendix,boundaries
RAW='1e670c79f5303922ca36a24b9fca42a3c55dd85ad7e91a17636d1f9a9bf28a40'
FULL='12fc7160cb47dd1861eaf623bbb5506e0741ad238f8eefc67f63471599b8047e'
CLEAN='5d4e927fad27e71ca02e18aa3ffc1be729412c803432c6bda873e5a3b06e905f'
def verify(pub,private=None,src=None,drafts=None,north=None):
 def old(p):return table(pull(pub,PR,p))
 def data(name):return [list(x.values())for x in table(Path(__file__).with_name(name+'-151.csv').read_bytes())]
 def values(r):return [list(map(str,row))for row in r]
 pro={q['编号']:q for q in old('production/list.csv')}
 cat={q['编号']:q for q in old('sources/cloud/catalog.csv')}
 assert K not in cat and K not in pro and pro['2015']['已生成音频']=='是'and '19P'in pro['2015']['制作范围']
 titles=re.compile('黄岩[蜜密][桔橘]|蒲宁|安东诺夫卡苹果|5277547577')
 assert all(not titles.search(q['作品'])and not(q['版本指纹']and FULL.startswith(q['版本指纹']))for q in pro.values())
 assert all(NAME in cat[k]['署名']for k in ('2160','2160-01','2804','S0677'))
 assert len(old('sources/cloud/ready.csv'))==872
 if north:
  poll=pull(north,NR,'content/beichao/753128.md').decode().splitlines()[521]
  assert TITLE in poll and NAME not in poll
 if private:
  root=private/'cloud'
  rawdir=(root/'135/directory.tmp').read_bytes();assert sha(rawdir)=='08b5febc59c7850d09e8dabadba79aaa4d3e38e0b5727728230d7cf938e6cecf'
  lines=['']+[clean(l)for l in rawdir.decode().splitlines()]
  assert lines[12932:12935]==['968',TITLE,NAME]and lines[12937:12940]==['2017-08-18','2017-08-18','完结']
  olddir,=(private/'library').glob('*/核对/论坛备份全目.csv');assert sha(olddir.read_bytes())=='91b22ae6cf1295c8b51582537fdb2a08f134af7e615cf13aa5fefc925a05f180'
  q,=[r for r in table(olddir.read_bytes())if r['主题号']=='973'];assert q['页面题名']==TITLE and q['链接'].endswith('/thread-973-1-1.html')
  audio=private/'records/audio';files=list(audio.glob('*.*'));assert len(files)>=7
  for f in files:
   s=f.read_text(encoding='utf-8-sig')
   if f.suffix=='.json':s=json.dumps(json.loads(s),ensure_ascii=False)
   assert not titles.search(s)and FULL[:12]not in s
  assert len([r for r in table((audio/'逐集视频.csv').read_bytes())if r['卷号']=='2015'])==19
  refs=[r for r in table((audio/'底稿对照.csv').read_bytes())if r['书目']=='读书人的新生命']
  assert len(refs)==24 and all(NAME in r.values()for r in refs)
 pos=data('orange-positions');reserved=data('orange-reserved')
 assert len(pos)==9 and len(reserved)==6 and [int(r[2])for r in reserved]==HELD
 assert sum(int(r[4])for r in reserved)==61 and sum(int(r[5])for r in pos[:4])==11306 and sum(int(r[5])for r in pos[4:])==1032
 assert set(HELD).isdisjoint({int(n)for r in pos for n in r[4].split(',')})
 rec=None
 if src:
  rec,o=probe(src);assert values(o)==reserved
 if drafts:
  b=(drafts/'原件/16683.csv').read_bytes();assert sha(b)==CLEAN
  stored=[[int(n),h,z]for n,h,z in (r.values()for r in table(b))]
  if rec is not None:assert rec==stored
  rec=stored
 if rec is not None:
  raw,p,a,ch,ann,positions=build(rec);full=b''.join(p)
  assert len(rec)==86 and sha(raw)==RAW and sha(full)==FULL and values(positions)==pos
  assert size(full)==size(raw)==11306
  x=norm(full);assert len(set(x[i:i+16]for i in range(len(x)-15)))==len(x)-15
  if drafts:
   assert (drafts/'00 存本.txt').read_bytes()==raw and (drafts/'02 整理正文.txt').read_bytes()==full
   for folder,tablefile,blocks,entries in [('分章','目录.csv',p,ch),('附录','附录目录.csv',a,ann)]:
    assert [f.read_bytes()for f in sorted((drafts/folder).glob('*.txt'))]==blocks
    assert [list(q.values())for q in table((drafts/tablefile).read_bytes())]==values(entries)
  if private:
   def peak(y,length):
    for n in (length,length+1):
     pool={x[i:i+n]for i in range(len(x)-n+1)}
     assert any(y[j:j+n]in pool for j in range(len(y)-n+1))==(n==length)
   samples=list((private/'library').glob('*/原卷与补遗/2015 */*/*.txt'));assert len(samples)==23
   peak('\n'.join(norm(p.read_bytes())for p in samples),5)
   for k,batch,longest in [('2160','026',5),('2160-01','090',6),('2804','088',6),('S0677','148',4)]:
    b=(root/batch/k/'02 整理正文.txt').read_bytes();assert sha(b)==cat[k]['存本SHA256']
    peak(norm(b),longest)
 print('S0897 题录、分件及保留位置通过。核验参数',*[key for key,z in [('pub',pub),('private',private),('src',src),('north',north),('drafts',drafts)]if z])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for arg in ('pub','--src','--private','--drafts','--north'):p.add_argument(arg,type=Path)
 verify(**vars(p.parse_args()))
