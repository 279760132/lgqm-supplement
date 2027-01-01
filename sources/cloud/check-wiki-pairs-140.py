"""三页旧修订与现有选本离线复核，输出仅含计数及元数据。"""
from pathlib import Path
from argparse import ArgumentParser
import csv,gzip,hashlib,html,io,json,re,subprocess
if not __debug__:raise SystemExit('请勿以 -O 运行')
PUBLIC='58286fd1e8995d472de142c46c33c38ca22b679b'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
CSV=Path(__file__).with_name('wiki-pairs-140.csv')
KEY=['编号','旧目录序号','页名','修订','快照UTC','页面SHA256','快照','旧页署名','原文链接','权属行','页脚行','校验行','已有项目','北朝帖','北朝PID','北朝正文行','正文段数','正文非空白字','正文段SHA256','原线索','对照结论','使用范围']
META={
 'S0857':(847,14492,'20201204175633','40e94d48940d85135f6e9decbddabe29ef2cfdf766c3c99ba716b4ab430dfebd','汪涵','https://www.zhihu.com/question/58600449/answer/160208672',462,625,'521–528','S0856',697671,9907592,'18–32','第三则八段同文，官坛852未核，不并号','知乎原答禁止转载，仅公开书目'),
 'S0679':(944,16483,'20201204172516','60272aff8b20327495d89e611d0218dc0631e523cfad1fbecaefcb2382e123f1','翔龙','https://zhuanlan.zhihu.com/p/28354702',458,553,'474–480','2182第3件',675445,9269296,'134–146','七段正文同文，官坛948未核，不并号','维持原选本，不扩大许可'),
 'S0730':(613,31213,'20221208072713','08b93bbac6010211874db22d55f8fa9643cf6799dc7feb8c6e86fee5f4e7c642','','','',341,'284–300','','','','','同名社团词条，不替代旧卷六章','保留署名与适用性限制')}
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(ls):return sha(('\n'.join(ls)+'\n').encode())
def get(root,rev,fn):return subprocess.check_output(['git','-C',root,'show',rev+':'+fn]).decode('utf-8-sig')
def rows(s):return list(csv.DictReader(io.StringIO(s)))
def clean(s):return html.unescape(re.sub('<[^>]*>','',s)).strip()
def probes(src,key,m,name,parts):
 n,rev,stamp,h,author,url,top,foot,*_=m
 b=(src/f'idx{n}.tmp').read_bytes();assert sha(b)==h
 s=b.decode();l=['']+s.splitlines();v=[clean(x)for x in l]
 assert re.search(r'"wgRevisionId":\s*(\d+)',s)[1]==str(rev)
 assert '<title>'+name+' - 临高启明 - 灰机wiki</title>'in s
 assert f'/web/{stamp}/https://creativecommons.org/licenses/by-sa/3.0/deed.zh'in l[foot]and '未经特别声明'in v[foot]
 if top:
  assert '版权归《临高启明》版权方和同人作者所有'in v[top]and '知乎：'+author in v[top+3]
  assert f'/web/{stamp}/'+url in l[top+7]
  assert '完结'in v[top+8]and not re.search(r'thread-\d+|[?&]tid=\d+',s)
  assert not re.search('转载|授权|禁止改编|有声|播讲',''.join(v[top+1:foot]))
 if n==847:
  a=[[v[i]]+v[l:r+1]for i,l,r in [(493,496,500),(503,506,514),(518,521,528),(532,535,542),(546,549,554)]]
  assert [len(q)for q in a]==[6,10,9,9,7]
  assert [sum(len(''.join(z.split()))for z in q)for q in a]==[117,242,449,227,140]
  assert digest(sum(a,[]))=='0371a6ff10259b14472240f81ade8b899e1e201c0b4a8db25c2d33ea45ea65a0'
  assert a[2][1:]==parts
 if n==944:assert v[474:481]==parts
 if n==613:
  assert '需要扩展'in v[284]and '格子裙俱乐部'in v[287]and '剧团'in v[290]
  assert v[295]=='成员'and '社团'in v[300]and '同人作品版权声明'not in s
def raw(path):
 targets={697671:(9907592,'0c13782f94723ad514ba172f0afe7e833f87902abbd649a29e343870fb58d2ee'),675445:(9269296,'a15eb6ff8ab97e6ff5a5c1f26940285ac31447e8f8472dc5c6e78112c7773f67')}
 with gzip.open(path,'rb')as f:
  for line in f:
   if b'697671'not in line and b'675445'not in line:continue
   d=json.loads(line);k=int(d['tid'])
   if k not in targets:continue
   pid,fp=targets.pop(k);p,=[p for p in d['posts']if int(p['pid'])==pid]
   assert sha(p['content'].encode())==fp
 assert not targets
def make(pub,north,src=None,archive=None):
 def read(fn):return get(pub,PUBLIC,'sources/cloud/'+fn)
 def by(fn):return {q['编号']:q for q in rows(read(fn+'.csv'))}
 directory=by('directory-135');prod={q['编号']:q for q in rows(get(pub,PUBLIC,'production/list.csv'))}
 results=[KEY];ready=by('ready');text=by('text/index');cat=by('catalog')
 for k,m in META.items():
  n,rev,stamp,h,author,url,top,foot,scope,other,thread,pid,loc,judgment,rights=m
  d=directory[k];assert d['目录序号']==str(n)and d['原线索']==cat[k]['来源']
  assert prod[k]['可开始制作']=='否'and k not in ready and cat[k]['分类']==('H'if k=='S0730'else'E')
  parts=[]
  if thread:
   selected=other.split('第')[0];assert selected in ready and prod[selected]['可开始制作']=='是'
   assert (selected in text)==(selected=='2182')
   assert ready[selected]['存本SHA256'].startswith(prod[selected]['版本指纹'])
   assert d['目录署名']==author
   t=['']+get(north,NORTH,f'content/beichao/{thread}.md').splitlines()
   if n==847:
    assert 'thread-852-'in d['原线索']and url in t[14]and '东莞义士'in t[10]
    parts=t[18:33:2];table=rows(read('answer-119.csv'))
    assert [q['段SHA256']for q in table]==[sha(v.encode())for v in parts]
    assert [int(q['知乎非空段'])for q in table]==list(range(19,27))
    assert [int(q['北朝行'])for q in table]==list(range(18,33,2))
    assert sha(('\n\n'.join(parts)+'\n').encode())==ready['S0856']['存本SHA256']
    assert 'disallowed'in read('answer-119.md')and '[130,242,449,227,140]'in read('check-answer-119.py')
   if n==944:
    assert 'thread-948-'in d['原线索']and '翔龙 于 2016-11-22 13:28:14'in t[128]
    parts=[v.strip()for v in t[134:147:2]]
    chap=read('text/2182/chapters/003.txt')
    assert [t[132]]+parts==[v for v in chap.splitlines()if v]
    assert sha(chap.encode())=='67fb14eca60d4d48a4cf94e7bbebecc72675f3f7c001bfcc813fbbd0c662016c'
  else:assert d['目录署名']=='原子光谱'and 'Gaius'in d['项目署名']
  if src:probes(src,k,m,d['目录题名'],parts)
  results.append(list(map(str,[k,n,d['目录题名'],rev,stamp,h,'https://web.archive.org/web/'+stamp+'/'+d['另版入口'],author,url,top,foot,scope,other,thread,pid,loc,len(parts)or'',sum(len(''.join(v.split()))for v in parts)or'',digest(parts)if parts else'',d['原线索'],judgment,rights])))
 if archive:raw(archive)
 return results
if __name__=='__main__':
 p=ArgumentParser()
 for k in ('pub','north','--src','--archive'):p.add_argument(k,type=Path)
 a=p.parse_args()
 assert make(**vars(a))==list(csv.reader(io.StringIO(CSV.read_text(encoding='utf-8-sig'))))
 print('核验通过。题录3项，既有选本2项，另计0项。已核参数',*[k for k,v in vars(a).items()if v])
