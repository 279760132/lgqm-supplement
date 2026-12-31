"""按旧页、北朝及镜像复核三个历史编号。参数为原书库、北朝库、同源镜像目录，可选第四参为存档库。"""
import csv, hashlib, io, re, subprocess, sys, unicodedata
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
R='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
works={
 '2288':('外务省的插曲','夏秋',716499,'885bd0d9db1cc38942ba4594e8030ef27152cdb90318a954ab553053e41c2c5c'),
 '2355':('巫盅宣判','ydw0514',668152,'1084a795f4c7a2921d500928c60b1bc61c2a289241bae24fc3a76fcf6e4986bf'),
 '2539':('沈睿明家的日常','黑屋里的粗胚',764231,'1d969ec34fe908b69c86104fdcbe67a67b84358a70cedc384dc08e6809cb45d5')}
def need(ok,why):
    if not ok:raise ValueError(why)
def sha(x):return hashlib.sha256(x.encode() if isinstance(x,str) else x).hexdigest()
def nm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
@lru_cache(None)
def src(rev,key):
    repo,repo_name,folder,ext={W:(1,'lgqm','data/wikitext/','.txt'),R:(1,'lgqm','content/','.md'),N:(2,'beichao','content/beichao/','.md'),M:(3,'lgqm-sjk','content/9025/','.md')}[rev]
    rel=folder+str(key)+ext
    s=subprocess.check_output(['git','-C',sys.argv[repo],'show',rev+':'+rel]).decode()
    return ['']+s.splitlines(),'https://github.com/lzjluzijie/'+repo_name+'/blob/'+rev+'/'+quote(rel)
def seg(rev,key,a,b):
    lines,url=src(rev,key)
    need(0<a<=b<len(lines),key)
    return '\n'.join(lines[a:b+1])+'\n',url+f'#L{a}-L{b}'
def make(names):
    stream=io.StringIO(newline='')
    out=csv.writer(stream,lineterminator='\n')
    out.writerow(names.split())
    return stream,out
here=Path(__file__).resolve().parent
def verify(name,stream):
    dest=here/(name+'-085.csv')
    need(dest.read_bytes()==stream.getvalue().encode('utf-8-sig'),name)
a,out=make('编号 作品 署名 原存起 原存止 旧页起 旧页止 原帖 起行 止行 镜像起 镜像止 非空白字符 归一字符 归一SHA256 旧页段SHA256 北朝段SHA256 镜像段SHA256 取舍与依据 旧页 北朝 镜像')
groups=[
 ('2288',1,1,39,39,14,14,14,14,'时间说明及借鉴刘大府同人的致谢'),
 ('2288',3,27,45,69,16,40,16,40,'会谈达成一致，来客离场'),
 ('2288',29,67,73,111,46,84,46,84,'另帖续接两人闲谈，以声音淡出收束'),
 ('2355',1,57,35,102,16,66,16,66,'主楼改后版。11处星号，暴力行刑，议定访刘'),
 ('2355',59,127,106,176,476,532,432,488,'标题所指34楼更新。黄禀坤同意引介，后谈购药'),
 ('2539',1,5,39,43,14,18,14,18,'作者明示未定后续，另存写作说明'),
 ('2539',7,13,50,56,44,50,42,48,'月夜家事，随后转入次日办公'),
 ('2539',15,21,60,66,252,258,226,232,'次日到任，接后帖手下无人可用'),
 ('2539',23,33,70,80,288,298,260,270,'司法权问题及一个月后返临高，停在回忆沈梦玲')]
bodies={k:[]for k in works}
for k,i,j,x,y,l,r,u,v,why in groups:
    title,author,tid,_=works[k]
    w=src(W,title)[0]
    need(author in w[7] and str(tid) in w[8] and '未完结'in w[26] and '待转正'in w[28],k)
    old,url=seg(W,title,x,y)
    orig,link=seg(N,tid,l,r)
    alt,ref=seg(M,tid,u,v)
    chunk=[s for s in old.splitlines()if s.strip()and not s.strip().startswith(('<','{{','}}'))]
    body=bodies[k]
    need(i==2*len(body)+1 and j==i+2*(len(chunk)-1),str((k,i,j)))
    body.extend(chunk)
    t=''.join(chunk); z=nm(t)
    need(z==nm(orig)==nm(alt),str((k,x,l,u)))
    out.writerow([k,title,author,i,j,x,y,tid,l,r,u,v,len(''.join(t.split())),len(z),sha(z),sha(old),sha(orig),sha(alt),why,url,link,ref])
for k,(title,author,tid,digest) in works.items():
    need(sha('\n\n'.join(bodies[k])+'\n')==digest,k+'续校原存')
stars=[len(x)for x in re.findall('[*]+',''.join(bodies['2355']))]
for rev in [N,M]:
    z=seg(rev,668152,16,66)[0].replace('\\','')
    need(stars==[len(x)for x in re.findall('[*]+',z)]==[4,4,2,4,4,4,4,4,4,4,3],'星号组数')
verify('stories',a)
b,tbl=make('编号 帖号或章节 起 止 证据与边界 行段SHA256 固定定位')
def add(k,rev,fn,i,j,why):
    s,url=seg(rev,fn,i,j)
    tbl.writerow([k,fn,i,j,why,sha(s),url])
    return s
add('2288',N,716499,150,158,'作者回复已改1636年，参照旧39与首帖14')
add('2288',N,716499,452,470,'xuelindiao请求将全文收进灰机Wiki，夏秋同意，仅指这项请求')
add('2288',N,714685,10,36,'夏秋在另题限定本帖可转帖吧，不外推至本篇及其他站点')
add('2355',N,667059,570,572,'ydw0514本人指向668152，题名异写同仁、宣判')
for i in (214,226,238):add('2355',N,668152,i,i,'作者说明已改主楼，红字说明不另外拼作续篇')
add('2355',N,668152,546,554,'作者说明方以智随后看明白，所指内容已在主楼58')
add('2355',N,667321,5104,5110,'2814原作者回复引用xuelindiao，明确题名、作者及原帖668152')
x=nm(''.join(bodies['2355']))
p=x[784:1180]
for rev,key,i,j,why in [(W,'巫盅宣判',64,68,'2355存21、23及25前52归一字。原顺序保留'),(W,'邪术同人急就章',1496,1498,'2814采用引段，首尾与2355不同'),(N,667321,4978,4982,'2814转引处，xuelindiao所发'),(M,667321,3370,3372,'同源镜像复核引段')]:
    z=nm(add('2355',rev,key,i,j,why))
    need(z.startswith(p) if key=='巫盅宣判' else z==p,'跨作品396字')
q=nm(add('2355',R,'0004/0224',46,48,'庭审，连续15、35、50归一字，均落在同一396字内，完整保留'))
for i,j in [(908,923),(936,971),(972,1022)]:need(x[i:j] in q,'庭审')
q=nm(add('2355',R,'0007/0090',42,42,'户口调查，连续60归一字，落在同一396字内，完整保留'))
need(x[1023:1083]in q,'户口调查')
add('2539',N,764231,4,18,'作者在题名标坑，后续尚未确定')
add('2539',N,764231,268,276,'未被采用指另一篇培养干部同人，非本篇状态')
add('2539',N,764231,358,370,'最后一则作者回帖是交流，未续正文')
add('2539',N,683200,548,566,'作者对另一篇限定梁存厚片段不入Wiki，不外推本篇')
verify('crossref',b)
if len(sys.argv)>4:
    private=Path(sys.argv[4])
    z=next(private.glob('library/*续校/主线可开工/2814 */02 正文.txt')).read_bytes()
    with (private/'records/audio/八部制作清单.csv').open(encoding='utf-8-sig') as f:
        r=[r for r in csv.DictReader(f)if r['卷号']=='2814'and r['分集']=='20']
    need(len(r)==1 and r[0]['底稿SHA256']==sha(z)=='7316346aff7f86604f4b7c4a861d01dbab2e2c720ea2c7f61697c8fb1ccdbf8e','已制选本')
    lines=['']+z.decode().splitlines()
    need('第二十节' in lines[1249] and '第二十一节'in lines[1339] and nm(''.join(lines[1319:1322]))==p,'第20节内引用')
print('三稿九段、十一处星号、转引及正篇同文通过。396字归一指纹',sha(p))
