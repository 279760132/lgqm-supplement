"""复验第2797号。私存根目录、补遗根目录、原书库根目录。"""
import csv,re,json,hashlib,sys,html,unicodedata,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
V,P,O=map(Path,sys.argv[1:4]);root=Path(__file__).resolve().parent;build='--build'in sys.argv
d=root/'2797' if build else V/'cloud/264/2797'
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
u='https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/'
def body(v):
 return html.unescape(re.sub('<[^>]+>','',re.sub('<i class="pstatus">.*?</i>','',v['content'],flags=re.S)))
def raw(name):
 data=(Path(name)if build else d/'原档'/name).read_bytes()
 file(d/'原档'/name,data);return data
k='2797';src=next((V/'library').glob('*续校/*/2797 *'))
b=(src/'02 正文.txt').read_bytes();file(d/'00 存本.txt',b);file(d/'02 整理正文.txt',b)
notes=(src/'03 附录.txt').read_bytes();file(d/'原档/续校附录.txt',notes)
rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
pages=['财经口 呵护无限可能的萌芽（修订版加对白互动版）','财经篇 呵护无限可能的萌芽']
ch=[['编号','顺序','分件名','起行','止行','非空白字符','SHA256','来源']]
ann=[['编号','顺序','分件名','非空白字符','SHA256','来源']]
pictures=[['编号','版本','维基行','续校行','文件名','处理','原行SHA256','来源']]
def add(name,x,url):
 j=len(ann);file(d/f'附录/{j:03}.txt',x);ann.append([k,j,name,size(x),h(x),url])
for n,page in enumerate(pages):
 wiki='https://github.com/lzjluzijie/lgqm/blob/'+rev+'/data/wikitext/'+page+'.txt'
 w=subprocess.check_output(['git','-C',O,'show',rev+':data/wikitext/'+page+'.txt'])
 file(d/('原档/'+page+'.txt'),w)
 ww=norm(w.decode());assert '未完结'in w.decode() and 'dxy112235'in w.decode()
 ls=(notes if n else b).decode().splitlines(True)
 for l in ls:assert norm(l.replace('〔图注 ',''))in ww,l[:9]
 a0=[1,13,111,135,173,189,209,231,233,245,383,569,589,623,631,640]if n else[1,61,121,133,149,159,182]
 wi=[39,62,214,247,290,314,341,370,388,407,585,821,853,900,917,948]if n else[41,112,192,211,233,250,275]
 if not n:add('修订版说明',(src/'01 卷首.txt').read_bytes(),wiki+'#L34-L39')
 for j,(a,z)in enumerate(zip(a0,a0[1:]),1):
  x=''.join(ls[a-1:z-1]).encode()
  url=wiki+f'#L{wi[j-1]}-L{wi[j]-1}'
  if n:add('旧版·'+(ls[a-1].strip() if j>1 else '版本关系及前言'),x,url)
  else:
   file(d/f'分章/{j:03}.txt',x);ch.append([k,j,ls[a-1].strip(),a,z-1,size(x),h(x),url])
 if n:assert b''.join((d/f'附录/{i:03}.txt').read_bytes()for i in range(2,17))==notes
 loc=[0]*6+[355,575,617,619,621]if n else [59,113,115,117,119]
 figs=[(i,l)for i,l in enumerate(w.decode().splitlines(),1)if l.startswith('[[Image:')]
 for (i,l),p in zip(figs,loc,strict=True):
  if p:assert norm(ls[p-1].replace('〔图注 ','')) in norm(l)
  pictures.append([k,'旧版'if n else '修订版',i,p or '',l.split('|')[0][8:],'图注随稿，原图待核'if p else '仅图，保留题名并登记原图位',h(l.encode()),wiki+f'#L{i}'])
r=json.loads(raw('raw651597.tmp'))['posts'];t=raw('raw651597.md').decode().splitlines()
idx=[i for i,l in enumerate(t)if l.endswith(' 发表了：')]
assert len(r)==len(idx)==5 and '作者：dxy112235'in body(r[0])
table0=[['编号','发文号','转载账号ID','旧稿起行','旧稿止行','发文归一长度','旧稿归一长度','归一对照','发文HTML字段SHA256','来源']]
for j,(v,(a,z))in enumerate(zip(r,[(1,110),(111,134),(135,172),(173,188),(189,208)],strict=True)):
 y=body(v)
 if j==4:
  y,tail=y.split('下面是调整暂时调整章节：')
  assert v['pid']==8577202 and '五道口的往事'in tail
  unit=('下面是调整暂时调整章节：\n\n'+tail.strip()+'\n').encode()
  assert size(unit)==1143 and norm(tail)==norm(''.join(t[253:270]))
  assert norm(tail)not in norm(notes.decode()) and norm(tail)not in norm(b.decode())
  add('北朝转载附暂调稿·二，五道口的往事',unit,u+'651597.md#L250-L270')
 z0=norm(''.join(ls[a-1:z]));assert (norm(y)==z0)==(j in (1,3,4))
 table0.append([k,v['pid'],v['uid'],a,z,len(norm(y)),len(z0),'前段同文，后附暂调稿'if j==4 else '同文'if norm(y)==z0 else '有差异，原件另存',h(v['content'].encode()),u+f'651597.md#L{idx[j]+1}-L{[112,146,168,206,270][j]}'])
table(root/'finance-posts-264.csv',table0);table(root/'finance-pictures-264.csv',pictures)
table(d/'目录.csv',ch);table(d/'附录目录.csv',ann)
if not build:
 for f,g in [('目录','chapters'),('附录目录','annex')]:assert (d/(f+'.csv')).read_bytes()==(P/f'sources/cloud/{g}-264.csv').read_bytes()
print('六节',size(b),'旧版',size(notes),'附录',len(ann)-1)
