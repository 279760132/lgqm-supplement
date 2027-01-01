"""依次传私存库、补遗库、原书库根目录。核固定107批时点，不覆盖制作侧字段。"""
import csv,hashlib,io,re,subprocess,sys
from pathlib import Path
from urllib.parse import quote
V,P,W=map(Path,sys.argv[1:])
PREF='31f52fe9fcc79d0257bb49d8fa30a978afd59453'
WREF='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def git(root,ref,path):return subprocess.check_output(['git','-C',str(root),'show',ref+':'+path])
def get(name):
    return list(csv.DictReader(io.StringIO(git(P,PREF,name).decode('utf-8-sig'))))
def h(b):return hashlib.sha256(b).hexdigest()
prod={r['编号']:r for r in get('production/list.csv')}
books={r['编号']:r for r in get('sources/cloud/catalog.csv')}
early={(r['期'],r['原号']):r for r in get('sources/cloud/early-items-058.csv') if r['编号']=='S0783'}
assert prod['S0805']['已生成音频']=='是' and prod['S0805']['制作范围']=='音频 9/9 集'
for k in ['2594','2178','S0783']:assert prod[k]['已生成音频']=='未见'
for pair,target in [(('1','7'),'S0805:37–39'),(('4','5'),'2594:43–51')]:
    rec=early[pair]
    assert rec['判断']=='异文择一' and not rec['选稿行'] and rec['对照']==target

refs={'2178':('003','元老院的黑历史','2017-03-31',20),'2594':('054','澳宋野史系列','2017-07-07',20),
      'S0805':('050','伪明政治笑话','2018-06-18',21),'S0783':('058','澳宋政治笑话集','2017-08-01',54)}
pages={};data={}
for k,(n,title,date,i)in refs.items():
    b=(V/'cloud'/n/k/'02 整理正文.txt').read_bytes()
    assert h(b)==books[k]['存本SHA256'] and h(b)[:12]==prod[k]['版本指纹']
    data[n]=['']+b.decode().splitlines()
    pages[k]=['']+git(W,WREF,'data/wikitext/'+title+'.txt').decode().splitlines()
    assert date in pages[k][i] and ('最近更新' if k=='2178' else '首次发布') in pages[k][i]
    if k!='2178':assert date>refs['2178'][2]
for n,sha in [('023','8b88b28f9131d8db8313f0f56ccba06e5dca17dec434aae7c56a2111cbc170bd'),('024','8096671b3c522ea289ba31b8f36efa99c91701d446d8cfbb4297a459a0b1dd6b')]:
    b=(V/'cloud'/n/'S0783/02 整理正文.txt').read_bytes()
    assert h(b)==sha
    data[n]=['']+b.decode().splitlines()
assert data['058'][33].startswith('8.') and '唉声叹气'not in ''.join(data['058']) and '第二次宋西战争结束后一个西班牙农村老太'not in ''.join(data['058'])
records=[
 (52,'2178','003','第52题',265,269,630,634,'军官俱乐部，题后另有拟书署名'),
 (52,'S0783','024','第一期第7则',33,35,103,105,'酒吧，058未选，择S0805'),
 (52,'S0805','050','第5则',37,39,73,75,'酒肆，伪明，项目九则音频齐'),
 (69,'2178','003','第69题',345,355,833,843,'台湾、荷兰人，末行三句点'),
 (69,'2594','054','第7题',43,51,88,96,'珠江、伪明，另署扎姆'),
 (69,'S0783','024','第四期第5则',279,289,363,373,'西班牙、腓力四世，058未选，择2594')]
rows=['2178题号 编号 核对稿批次 题次 起行 止行 旧页起 旧页止 对照 原字节SHA256 原页SHA256 来源'.split()]
def trim(s):
    return re.sub(r'[\W_]+','',s)
for seq,k,n,title,lo,hi,a,b,note in records:
    raw=('\n'.join(data[n][lo:hi+1])+'\n').encode()
    old=('\n'.join(pages[k][a:b+1])+'\n').encode()
    assert trim(raw.decode())==trim(old.decode())
    if k=='S0783':assert data['023'][lo:hi+1]==data['024'][lo:hi+1]
    if k=='2178':assert raw==old
    link='https://github.com/lzjluzijie/lgqm/blob/'+WREF+'/data/wikitext/'+quote(refs[k][1])+'.txt#L'+str(a)+'-L'+str(b)
    rows.append(list(map(str,[seq,k,n,title,lo,hi,a,b,note,h(raw),h(old),link])))
path=Path(__file__).with_name('variants-2178-110.csv')
assert list(csv.reader(path.open(encoding='utf-8-sig')))==rows
print('2178 两题各三版，原页逐段定位，旧稿与现选范围已区分。')
