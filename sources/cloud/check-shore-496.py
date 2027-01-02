"""参数为私库与补遗库。用 - 代私库可复核公开题名、分件和正文。"""
from pathlib import Path
import csv,hashlib,sys,json,re,unicodedata
assert __debug__
v,p=map(Path,sys.argv[1:3]);make='--make' in sys.argv
c=p/'sources/cloud';w=Path('shore496') if make else c
a='S0401';k=a+'-01';b='S0974'
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(t):return hashlib.sha256(t).hexdigest()
def emit(path,ls):
 if make:
  with path.open('w',encoding='utf-8-sig',newline='')as stream:
   z=csv.DictWriter(stream,ls[0],lineterminator='\n');z.writeheader();z.writerows(ls)
 assert read(path)==ls
q=[r for r in read(c/'reposts-421.csv') if r['编号']==a]
assert len(q)==3
url=q[0]['来源']
ref=(p/'content/2026/0097.md').read_text().splitlines()
assert '星白Knut' in ref[4] and '《髡国奇妙物语》'in ref[374] and '《澳宋战争之王》'in ref[378]
assert '都是在一个世界观下' in ref[374]
link='https://github.com/279760132/lgqm-supplement/blob/2dfaf1eadaa5aec1b5d0dd30edef3bacfd265389/content/2026/0097.md#L375-L379'
emit(w/'shore-titles-496.csv',[dict(编号=i,作品=t,作者='星白Knut',卷='2026',节='97',行=str(n),行SHA256=sha(ref[n-1].encode()),定位=link,关系=why)for i,t,n,why in [(b,'髡国奇妙物语',375,'同一世界观他作，未见正文，未确认发表'),('S0094','澳宋战争之王',379,'明确承接，不能以卷2026替代')]])
f=w/k if make else c/'text'/k
x=(f/('02 整理正文.txt' if make else 'manuscript.txt')).read_bytes()
assert x==(f/('分章' if make else 'chapters')/'001.txt').read_bytes()
assert sha(x)==q[0]['原件SHA256'] and len(b''.join(x.split()))>0
s=x.decode();ln=s.splitlines()
assert len(ln)==319 and len(''.join(s.split()))==8720
assert all(y in ln[i-1]for i,y in [(1,'上 雷州篇'),(5,'季升'),(69,'王星白元老的女儿'),(215,'关起来'),(265,'逃出去'),(317,'三人'),(319,'朝临高的方向渡海而去')])
assert not re.search(r'[*＊□■�]',s)
z=re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
assert len(z)==7596 and z[983:1002].startswith('7分钟') and z[2398:2425].endswith('在此长眠')
emit(f/'目录.csv' if make else c/'chapters-496.csv',[dict(编号=k,顺序='1',分件名='上 雷州篇',起行='1',止行='319',非空白字符='8720',SHA256=sha(x),来源=url)])
if make:
 emit(f/'来源与校记.csv',[dict(编号=k,作品='眺望那绯红的彼岸·上 雷州篇',署名='星白Knut',基线='十三辑分选496',分类='A',云端存档='公开选本及分章，旧原档保留',选用范围='仅发文532352889《上 雷州篇》319行，三人离开雷州渡海为止',非空白字符='8720',存本SHA256=sha(x),制作核查='本项目2026为另作，与S0224仅短句同文。上篇不与母号重排',来源=url,复核说明='仅上篇')])
 ls=[]
 for u,vv in json.loads((w/'queries.json').read_text()):
  ls.append(dict(检索=u.split(' -repo:')[0]+'（排除项目两库）',平台='GitHub默认分支',上限='20',返回=str(len(vv)),命中='、'.join(vv),结论='海南房产链接汇集，未见同人' if vv else '未检得同题正文'))
 emit(w/'shore-search-496.csv',ls)
else:
 catalog={r['编号']:r for r in read(c/'catalog.csv')}
 assert catalog[k]['存本SHA256']==catalog[a]['存本SHA256']==sha(x) and catalog[a]['分类']=='C' and catalog[k]['分类']=='A'
 assert catalog[b]['来源']==link and catalog[b]['分类']=='E' and not catalog[b]['存本SHA256']
 assert [r['返回']for r in read(w/'shore-search-496.csv')]==['0','0','1','0']
if str(v)!='-':
 d=next(v.glob('library/*十三辑/分书/S0401 *'))
 assert (d/'02 校读正文.txt').read_bytes()==x
 for r in q:
  t=next((d/('分件' if r['分区']=='正文'else '附录')).glob(f"{int(r['原序']):03} *txt")).read_bytes()
  assert sha(t)==r['原件SHA256']
  if r['发文号']=='532352886':assert '雷州篇' in t.decode() and '临高篇' in t.decode()
 verified=[]
 for i,num in enumerate(['S0401','S0094','S0094','S0383','S0383']):
  y=((w if make else v/'cloud/496')/f'records/{i}.json').read_bytes()
  m=json.loads(y)
  assert m['k']==num and m['response']==dict(url=m['u'],archived_snapshots={},timestamp='20261231')
  verified.append(dict(编号=num,定位=m['u'],查档时间=m['time'],平台='Internet Archive 可用性接口',结果='未返回快照',回执SHA256=sha(y)))
 emit(w/'receipts-496.csv',verified)
print('496 上篇319行、两题作者引证及检索记录核合')
