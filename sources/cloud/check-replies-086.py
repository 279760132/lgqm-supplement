"""原书库、北朝、同源镜像三个本地目录。只核对公开段落定位与指纹，不输出正文。"""
import csv, hashlib, io, re, subprocess, sys, unicodedata
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
R='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def need(ok,label):
    if not ok:raise ValueError(label)
def sha(t):return hashlib.sha256(t.encode()).hexdigest()
def nm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
@lru_cache(None)
def obj(rev,key):
    idx,repo,pre,end={N:(2,'beichao','content/beichao/','.md'),M:(3,'lgqm-sjk','content/9025/','.md'),R:(1,'lgqm','content/','.md'),W:(1,'lgqm','data/wikitext/','.txt')}[rev]
    fn=pre+str(key)+end
    data=subprocess.check_output(['git','-C',sys.argv[idx],'show',rev+':'+fn]).decode()
    return ['']+data.splitlines(),'https://github.com/lzjluzijie/'+repo+'/blob/'+rev+'/'+quote(fn)
def src(rev,key,x,y):
    ls,url=obj(rev,key)
    need(0<x<=y<len(ls),key)
    return '\n'.join(ls[x:y+1])+'\n',url+f'#L{x}-L{y}'
def make(header):
    buf=io.StringIO(newline='')
    writer=csv.writer(buf,lineterminator='\n')
    writer.writerow(header.split())
    return buf,writer
def verify(name,buf):
    dest=Path(__file__).with_name(name+'-086.csv')
    need(dest.read_bytes()==buf.getvalue().encode('utf-8-sig'),name)
a,w=make('编号 署名 类别 原帖 署名行 首行 末行 镜像署名行 镜像首行 镜像末行 非空白字符 归一字符 北朝SHA256 镜像SHA256 归一SHA256 证据 北朝原位 镜像原位')
items=[
 ('S0848','TSHT2012',746207,260,240,264,264,244,244,'前注','作者提示可由原作者改用及姓名问题，非通用转载许可'),
 ('S0848','TSHT2012',746207,260,240,266,278,246,258,'正文一','接警、下令出援。原270旧城方位自注留在原位'),
 ('S0848','TSHT2012',746207,378,346,382,386,350,354,'正文二','承接出援，切至船上抗击。苟二主动收队，揭出分兵用意'),
 ('S0848','TSHT2012',746207,378,346,388,388,356,356,'后注','原作者可酌改人名，不推定其他站点获准转载'),
 ('S0849','米哈伊尔诺维奇',678140,80,80,84,102,84,102,'正文','播报由社会动荡推到停电警报，黑屏即叙事结尾'),
 ('S0849','米哈伊尔诺维奇',678140,80,80,104,104,104,104,'声明','作者明示虚构，另存'),
 ('S0850','TSHT2011',678140,168,164,170,170,166,166,'题前评语','仅存上下文，故事自172起'),
 ('S0850','TSHT2011',678140,168,164,172,174,168,170,'正文','百年庆典后回到D日，时空重置为结尾。仅提背景曲名'),
 ('S0850','为了吃饭，前进',678140,178,174,188,188,182,182,'异署续梗','此楼引文部分重复上一则，答话另设时间地点，不并作正文')]
chosen={}
for k,au,n,p,q,l,r,s,t,label,why in items:
    for rev,head,last in [(N,p,r),(M,q,t)]:
        lines=obj(rev,n)[0]
        need(lines[head].startswith(au+' 于 ')and not any(' 发表了：'in x and not x.startswith('>')for x in lines[head+1:last+1]),k+'署名边界')
    z,url=src(N,n,l,r)
    m,link=src(M,n,s,t)
    need(nm(z)==nm(m),k+'镜像')
    if label.startswith('正文'):chosen.setdefault(k,[]).append(z)
    w.writerow([k,au,label,n,p,l,r,q,s,t,len(''.join(z.split())),len(nm(z)),sha(z),sha(m),sha(nm(z)),why,url,link])
verify('replies',a)
for k,size in [('S0848',1410),('S0849',489),('S0850',270)]:
    need(len(nm(''.join(chosen[k])))==size,k)
need('同人' in src(N,746207,22,24)[0] and '同人' in src(N,746207,222,222)[0],'约稿')
need('作者看着合适' in src(N,746207,264,264)[0] and '合适' in src(N,746207,388,388)[0],'说明')
need('X月' in src(N,678140,86,86)[0] and '黑屏' in src(N,678140,102,102)[0],'日期和结尾')
need('XXX位面YYYY宇宙' in src(N,678140,172,172)[0] and 'D日' in src(N,678140,174,174)[0],'代称和结尾')
need('3414693556' in src(W,'一百年后......',10,11)[0] and '拍卖' in src(W,'一百年后......',35,35)[0],'2061')
need('2266880206' in src(N,613300,1578,1578)[0],'S0681')
need(all(x in src(R,'0008/0083',104,104)[0]for x in ('李冬','朱四')) and '米龙韬' in src(R,'0008/0084',28,28)[0],'人物')
def flat(lines):
    result=[];where=[]
    for i,s in lines:
        u=nm(s)
        result.append(u)
        where.extend((i,j+1)for j in range(len(u)))
    return ''.join(result),where
fan=flat([(i,obj(N,746207)[0][i])for lo,hi in [(266,278),(382,386)]for i in range(lo,hi+1)])
book=flat(enumerate(obj(R,'0008/0084')[0]))
b,v=make('编号 同人起行 起位 同人止行 止位 正篇起行 起位正篇 正篇止行 止位正篇 连续归一字 归一段SHA256 同人 正篇 处理')
x,px=fan;y,py=book
allpos=set();count=0
for i in range(len(x)-14):
    j=y.find(x[i:i+15])
    while j!=-1:
        if not i or not j or x[i-1]!=y[j-1]:
            length=15
            while i+length<len(x)and j+length<len(y) and x[i+length]==y[j+length]:length+=1
            allpos.update(range(i,i+length));count+=1
            fr=src(N,746207,px[i][0],px[i+length-1][0])[1]
            tr=src(R,'0008/0084',py[j][0],py[j+length-1][0])[1]
            v.writerow(['S0848',*px[i],*px[i+length-1],*py[j],*py[j+length-1],length,sha(x[i:i+length]),fr,tr,'全留'])
        j=y.find(x[i:i+15],j+1)
need(count==12 and len(allpos)==270,'同文')
verify('parallel-fengchuan',b)
print('三题9处发文、12处270字正篇同文复验通过')
