"""核第一部全部十六章、原字和待核标记。参数为公库、私库或 -。"""
import hashlib,sys,io,re,csv,json,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('需启用断言')
P,V=map(Path,sys.argv[1:3]);C=P/'sources/cloud'
k='S0515-01';d=V/'cloud/142/S0515';make='--make'in sys.argv
w=Path('ridge489')if make else C
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def save(f,head,rows):
 x=io.StringIO();o=csv.writer(x,lineterminator='\n');o.writerow(head);o.writerows(rows)
 saveb(f,x.getvalue().encode('utf-8-sig'))
def saveb(f,b):
 if make:f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
 else:assert b==f.read_bytes(),f
def get(key):return [r for r in read(C/(key+'-142.csv'))if r['编号']=='S0515']
ch=get('chapters')[:16];pos=get('positions')[:16]
src=read(C/'cavalry-242.csv');assert len(ch)==len(pos)==len(src)==16
folder=w/k if make else C/'text'/k
items=[];data=b'';maps={};start=1
for i,(r,s,z)in enumerate(zip(ch,src,pos),1):
 b=(d/f'分章/{i:03}.txt').read_bytes()if str(V)!='-'else (folder/f'chapters/{i:03}.txt').read_bytes()
 saveb(folder/(f'分章/{i:03}.txt' if make else f'chapters/{i:03}.txt'),b)
 assert r['SHA256']==sha(b)==s['原分件SHA256']==z['SHA256']
 assert int(r['顺序'])==int(s['章号'])+1==i and s['正文题']==r['分件名']
 assert start==int(r['起行']) and int(r['止行'])==start+len(b.decode().rstrip().splitlines())-1
 for j,h in enumerate(z['旧页行'].split(',')):maps[start+j]=[i,int(h)]
 start+=len(b.decode().splitlines());r['止行']=str(start-1);data+=b;items.append([k,*list(r.values())[1:]])
saveb(folder/('02 整理正文.txt' if make else 'manuscript.txt'),data)
h=sha(data);assert h=='b5b4ec37c25c84acc25f2c9f8c4b977add2d0eb8bd5a9a476848a480f34d7d87'
s=data.decode();ls=['']+s.splitlines()
assert len(''.join(s.split()))==42154 and len(norm(s))==38333 and len(ls)==202 and ls[200].endswith('（第1部分结束）')
assert len(set(norm(x)for x in ls if len(norm(x))>=19))==sum(len(norm(x))>=19 for x in ls)
assert all(l.count(a)==l.count(b)for l in ls for a,b in [('“','”'),('‘','’')])
assert [s.count(z)for z in ['谢孟桥','巴尔达奇','“','（','）','《','》']]==[9,5,105,67,67,7,7]
assert [(i,m.start()+1)for i,l in enumerate(ls)for m in re.finditer('[*＊■□�]',l)]==[(43,293),(168,114),(169,15),(169,225)]
assert '装填huo药'in ls[169] and '购买火铳'in ls[171]
assert '射' in ls[109] and '鸟铳'in ls[109]and '王印已赐'in ls[198]
if str(V)!='-':
 n=json.loads((d/'原页.json').read_bytes())['节点']
 assert all(n[str(t)][1]==ls[i] for i,(_,t)in maps.items())
 assert data==(d/'02 整理正文.txt').read_bytes()[:len(data)] and n['628'][1].startswith('第十六章')
assert all(maps[i][1]==j for i,j in [(43,452),(168,588),(169,589),(200,626)])
save(folder/'目录.csv' if make else C/'chapters-489.csv',list(ch[0]),items)
notes={38:'本季骑术进展',41:'并排骑马，遇熟人',43:'访客和骑兵身份有明文，单星读星号，未还原',47:'军制与马具讨论',49:'军粮供应问题',52:'交谈的后果',109:'库页试铳，非第十三章同句异本',164:'两处人名各双叉，逐个读叉，不补姓名',167:'礼物展示',168:'见过火铳的推测，单星读星号',169:'试射与反应，两处单星各读星号，huo药及英语原存',170:'说明见识和购买意向',171:'对方有购买意愿',172:'商议交易',198:'授印及条约',200:'返济州及第一部结束'}
save(w/'ridge-scenes-489.csv','编号 分件 合稿行 旧页行 单星列 双叉起列 行SHA256 处理'.split(),[[k,maps[i][0],i,maps[i][1],'、'.join(str(m.start()+1)for m in re.finditer(r'\*',ls[i])),'、'.join(str(m.start()+1)for m in re.finditer('××',ls[i])),sha(ls[i].encode()),x]for i,x in notes.items()])
if make:
 save(folder/'来源与校记.csv',list(read(C/'catalog.csv')[0]),[[k,'朔方辰星高·肇始练兵多般误','薤露梦浮桥','第一部分整卷复核489','A','公开选本及分章，旧原档保留','第一部分第零至十五章，卷终标记在第十五章末，含四处原星及两处双叉，见489校记',42154,h,'已核项目记录、两种姓名写法及分部题，母号不另录第一部',ch[0]['来源'],'']])
print('489 第一部十六章回拼42154字，四颗原星及两对叉号在位，原行核合',len(maps))
