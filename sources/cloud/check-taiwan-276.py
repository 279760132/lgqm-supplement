"""复验开荒台湾。私存根目录、补遗根目录、原书库根目录。"""
import csv,re,json,hashlib,sys,html,unicodedata,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
V,P,O=map(Path,sys.argv[1:4]);root=Path(__file__).resolve().parent;build='--build'in sys.argv
def h(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def file(f,b):
 if build:f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 else:assert f.read_bytes()==b
def table(f,rs):
 if build:
  with f.open('w',encoding='utf-8-sig',newline='')as g:csv.writer(g,lineterminator='\n').writerows(rs)
 else:assert list(csv.reader(f.open(encoding='utf-8-sig')))==[list(map(str,r))for r in rs]
rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
k='2388';d=root/k if build else V/'cloud/276/2388'
p='data/wikitext/开荒台湾.txt'
u='https://github.com/lzjluzijie/lgqm/blob/'+rev+'/'+p
wiki=subprocess.check_output(['git','-C',O,'show',rev+':'+p]);w=wiki.decode().splitlines()
file(d/'原档/开荒台湾.txt',wiki)
src=next((V/'library').glob('*续校/*/2388 *'))
b=(src/'02 正文.txt').read_bytes();file(d/'00 存本.txt',b)
assert size(b)==59869 and '未完结'in ''.join(w[:32])
ls=b.decode().splitlines(True);assert set(ls[1::2])=={'\n'} and len(ls)==853
ww={j:w[j-1].strip()for j in range(37,928)if w[j-1].strip()};assert len(ww)==446
def flat(t):return ''.join(t.split())
f=d/'原档/灰机-18399.txt'
if build or len(sys.argv)>4 and sys.argv[4]!='-':
 from lxml import html as parser
 raw=(Path('leads273/2388-wiki0.tmp')if build else Path(sys.argv[4])).read_bytes()
 assert h(raw)=='2fe5fed3c7bf97b2742d56dfaae4aec5e6a21902033a11ff6ddf4608593dd18c'and 'wgRevisionId":18399,'in raw.decode()
 text=parser.fromstring(raw).xpath('//*[@id="mw-content-text"]')[0].text_content()
 assert not re.search(r'https?://|cookie|token|sid=',text,re.I)
 file(f,text.encode())
body=flat(''.join(ww.values()).replace("'"*3,''))
assert len(body)==62230 and flat(f.read_text())[164:]==body and 'QQ13734714'in f.read_text()
dups=[['编号','首次起','止','重出起','重出止','段数','字符','原段换行SHA256','来源']]
for a,z,r in [(51,51,53),(79,85,87),(111,127,129),(301,309,311)]:
 chunk=[ww[i]for i in range(a,z+1,2)]
 assert chunk==[ww.pop(i)for i in range(r,r+z-a+1,2)]
 data='\n'.join(chunk).encode()
 dups.append([k,a,z,r,r+z-a,len(chunk),size(data),h(data),u+f'#L{a}-L{r+z-a}'])
assert len(ww)==427
table(root/'taiwan-duplicates-276.csv',dups)
location={};edits=[['编号','原页行','续校行','位置','处理','原行SHA256','续校行SHA256','整理行SHA256','来源']]
endings={275:'管家答话后转村长安排',411:'王二小答话后转动作',515:'李新年问话后换发言人'}
out=list(ls)
for j,(i,x)in zip(range(1,854,2),ww.items(),strict=True):
 location[j]=i;y=ls[j-1].rstrip('\n');plain=x.replace("'"*3,'')
 assert plain.replace('囗','口').removeprefix('冫')==y
 if j in endings:
  assert y.count('“')==y.count('”')+1
  out[j-1]=y+'”\n'
 def rec(pos,why):
  edits.append([k,i,j,pos,why,h(x.encode()),h(ls[j-1].encode()),h(out[j-1].encode()),u+'#L'+str(i)])
 for m in re.finditer('囗',plain):rec(m.start()+1,'沿用续校囗作口')
 if plain.startswith('冫'):rec(1,'沿用续校去孤立冫')
 for m in re.finditer(r'\*+',y):rec(str(m.start()+1)+'至'+str(m.end()),'原星号待查')
 if j in endings:rec(len(y)+1,'补右双引号，'+endings[j])
 if j==153:rec(71,'竖线及左单引号异常，待查')
 if j==539:rec(81,'右双引号未配对，起点不明保留')
 if y=='.':rec(1,'独行点保留，作停顿')
table(root/'taiwan-edits-276.csv',edits)
s=''.join(out);file(d/'02 整理正文.txt',s.encode())
assert size(s.encode())==59872 and s.count('”')-s.count('“')==1
for j in endings:out[j-1]=out[j-1][:-2]+'\n'
assert ''.join(out).encode()==b
ch=[['编号','顺序','分件名','起行','止行','非空白字符','SHA256','来源']]
heads=[j for j,i in location.items()if ww[i].startswith("'"*3)]
assert len(heads)==12
points=sorted(heads+[1,285,497,854])
t=s.splitlines(True)
for j,(a,e)in enumerate(zip(points,points[1:]),1):
 title='李东田与高雄安置'if a==1 else ls[a-1].strip()
 z=e-1;x=''.join(t[a-1:z]).encode()
 file(d/f'分章/{j:03}.txt',x)
 ch.append([k,j,title,a,z,size(x),h(x),u+f'#L{location[a]}-L{location[z if z%2 else z-1]}'])
table(d/'目录.csv',ch)
if not build:assert (d/'目录.csv').read_bytes()==(root/'chapters-276.csv').read_bytes()
print(size(s.encode()),h(s.encode()),len(ch)-1,len(edits)-1)
