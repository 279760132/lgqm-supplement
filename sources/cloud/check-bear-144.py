"""S0555 项目排重、章节来源、选本和另存位置离线复核。无网络或写入。"""
import argparse,csv,difflib,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote
if not __debug__:raise SystemExit('请勿在 -O 模式核验')
PR='4d2746b13b396470dd02fcd556044b19ae54ac6b'
FP='bb9266eb253fca3360ab954ae049ae9f3cfaea5fafc6408c4c74e9f55d8723c0'
FULL='730cd773048ed11b43fe516ac0aacb1c203583f55b1a3f4cb9e78715197f056d'
SOURCE='98da069e14bc099bc47cf878d3750d3270371f94a220cc50b9e04cc6bb93db87'
K='S0555';TITLE='契卡楼档案之熊出没';AUTHOR='炼金术士界明程';STAMP='20240616115846'
GROUP=[('S0407','梅花社',4314),('S0437','禁婆案',4858),('S0563','唐可德',5149),(K,'熊出没',6918),('S0438','雨中人',7145)]
IDS=[*range(297,309),*range(311,318),*range(320,333),*range(334,344),362]
def h(b):return hashlib.sha256(b).hexdigest()
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold()if c.isalnum())
def size(buf):return len(''.join(buf.decode().split()))
def pack(ls):return ('\n'.join(ls)+'\n').encode()
def overlap(x,y):return difflib.SequenceMatcher(None,norm(x.decode()),norm(y.decode('utf-8-sig')),autojunk=False).find_longest_match().size
def table(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def probe(src,entry,held):
 data=json.loads((src/'idx1386.json').read_bytes());info=data['archived_snapshots']['closest']
 assert data['url']==entry and info['timestamp']==STAMP and info['available'] and str(info['status'])=='200'
 assert info['url'].replace('http://web.','https://web.')=='https://web.archive.org/web/'+STAMP+'/'+entry
 b=(src/'idx1386.tmp').read_bytes();assert h(b)==FP
 s=b.decode();t=['']+s.splitlines()
 v=[html.unescape(re.sub('<[^>]+>','',z)).strip()for z in t]
 assert re.search(r'"wgRevisionId":\s*(\d+)',s)[1]=='32546'
 assert '版权归《临高启明》版权方和同人作者所有'in v[297]and '未经特别声明'in v[362]and 'CC BY-SA 3.0'in v[362]
 assert TITLE==v[298]and '官方论坛'in v[299]and v[300].startswith(AUTHOR)
 assert '/https://www.lgqmonline.top/thread-6918-1-1.html'in t[304]and TITLE in v[304]
 assert v[305].startswith('未完结')and all(v[n].startswith('2020-09-01')for n in [306,307])and '3.6'in v[308]
 assert '第四个故事'in v[311]and '前三个故事'in v[312]
 for j,(_,name,_) in enumerate(GROUP,313):
  assert ('契卡楼档案之'+name)in v[j]and ('已完结'in v[j])==(j<316)
  if j==316:assert 'selflink'in t[j]
  else:assert '/wiki/契卡楼档案之'+name in unquote(t[j])
 assert [i for i in range(310,344)if '<h2>'in t[i]]==[320,334]
 assert not re.search('转载|授权|禁止改编|有声|播讲',''.join(v[310:344]))
 assert v[327].startswith('“') and v[327][16]=='”'and h(v[327][:17].encode())==held
 return [(n,h(t[n].encode()),v[n]if n!=327 else v[n][17:])for n in IDS]
def check(pub,src=None,private=None,drafts=None):
 def get(p):return subprocess.check_output(['git','-C',pub,'show',PR+':'+p])
 def records(p):return {q['编号']:q for q in table(get(p+'.csv'))}
 links=records('sources/links');project=records('production/list');d=records('sources/cloud/directory-135')[K]
 cat=records('sources/cloud/catalog');assert cat[K]['分类']=='E'and d['目录序号']=='1386'and d['目录千字']=='2.2'
 assert d['目录题名']==TITLE and d['目录署名']==AUTHOR and d['目录状态']=='未完结'
 assert d['起更']==d['目录末更']=='2020-09-01'and d['原线索']==links[K]['入口']
 for k,name,tid in GROUP:
  assert links[k]['入口']==f'https://lgqmonline.top/thread-{tid}-1-1.html'
  assert links[k]['署名或账号']==AUTHOR and project[k]['作品']=='契卡楼档案之'+name
 assert [k for k,r in project.items()if '熊出没'in r['作品']]==[K]
 assert project[K]['可开始制作']=='否'and all(project[K][c]=='未见'for c in ('已生成音频','已制成视频','已上传B站'))
 assert not any(x['版本指纹']and FULL.startswith(x['版本指纹'])for x in project.values())
 ptr,=table(Path(__file__).with_name('reserved-144.csv').read_bytes())
 assert list(ptr.values())[:6]==[K,'1','327','1','17','d0b925453b9f0d38f3f3443b63409d6ee51a0eee0e9b78c67f83154d03c518e5']
 entry=d['另版入口'];url='https://web.archive.org/web/'+STAMP+'/'+entry
 orig=probe(src,entry,ptr['略文SHA256'])if src else None
 if drafts:
  b=(drafts/'原件/32546.csv').read_bytes();assert h(b)=='c3c37ff0d29e9263b6926be003ee2dc387f7319cd3fa619331b5a45ad9a43848'
  stored=[(int(n),sha,z)for n,sha,z in (q.values()for q in table(b))]
  if orig:assert orig==stored
  orig=stored
 if orig:
  v={n:z for n,sha,z in orig};assert list(v)==IDS
  assert v[320]=='第一节 冰河'and v[334]=='第二节 袭击'and v[343]=='（未完待续）'
  def lines(a,b):return [v[n]for n in range(a,b+1)]
  a=lines(320,332);b=lines(334,342)
  assert len(set(a+b))==22 and all(not re.search('[*＊□�]',z)and z.count('“')==z.count('”')for z in a+b)
  raw=pack(a+['']+b);parts=[('\n\n'.join(a)+'\n\n').encode(),('\n\n'.join(b)+'\n').encode()];full=b''.join(parts)
  assert h(raw)==SOURCE and h(full)==FULL and size(raw)==size(full)==3230 and [size(x)for x in parts]==[1771,1459]
  annex=[pack(lines(297,308)+['',v[362]]),pack(lines(311,317)),pack([v[343]])]
  assert [size(x)for x in annex]==[254,228,6]
  for (k,_,_),expected in zip(GROUP[:3],[7,6,6]):
   other=get('sources/cloud/text/'+k+'/manuscript.txt')
   assert h(other)==cat[k]['存本SHA256']and overlap(full,other)==expected
  if drafts:
   assert (drafts/'00 存本.txt').read_bytes()==raw and (drafts/'02 整理正文.txt').read_bytes()==full
   assert [p.read_bytes()for p in sorted((drafts/'分章').glob('*.txt'))]==parts
   assert [p.read_bytes()for p in sorted((drafts/'附录').glob('*.txt'))]==annex
   directory=table((drafts/'目录.csv').read_bytes());assert len(directory)==2
   start=1
   for i,(q,buf)in enumerate(zip(directory,parts),1):
    end=start+len(buf.splitlines())-1
    assert list(q.values())==[K,str(i),buf.decode().splitlines()[0],str(start),str(end),str(size(buf)),h(buf),url]
    start=end+1
 others=[q for q in table(get('sources/continued-parts.csv'))if q['编号']=='2295'and q['分区']=='正文'and 17<=int(q['顺序'])<=21]
 assert [q['分件']for q in others]==['熊出没（一）','熊出没（二）','迷茫（三）','熊出没（四）','熊出没（五）']
 if private:
  audio=list((private/'records/audio').glob('*.*'));assert len(audio)>=7
  for p in audio:
   s=p.read_text(encoding='utf-8-sig')
   if p.suffix=='.json':s=json.dumps(json.loads(s),ensure_ascii=False)
   assert not re.search('契卡楼|熊出没|炼金术士界明程|牛永贵|黑熊进村|S0555|730cd773048e',s)
  for q,expected in zip(others,[4,5,5,5,4]):
   one,=(private/'library').glob('*/分书/2295 */分件/'+q['顺序'].zfill(3)+' *.txt')
   assert h(one.read_bytes())==q['整理后 SHA256']
   if orig:assert overlap(full,one.read_bytes())==expected
 print('S0555核验通过。已核参数',*[k for k,v in locals().copy().items()if k in ('pub','src','private','drafts')and v])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('pub','--src','--private','--drafts'):p.add_argument(k,type=Path)
 check(**vars(p.parse_args()))
