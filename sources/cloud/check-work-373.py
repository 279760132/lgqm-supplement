import csv,html,re,hashlib,json,unicodedata,subprocess,gzip
from pathlib import Path
K='N0004';CHILD='N0004-04'
AUTHOR='表情生动泰瑞尔'
REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
FILE='content/beichao/724328.md'
HASH='b5840da6153cf1a578a5b01bf31b47d45fe19e95a69d0f51787d0118f84d117a'
def url(a,b):return f'https://github.com/lzjluzijie/beichao/blob/{REV}/{FILE}#L{a}-L{b}'
def original(private):
    x=private/'library/临高启明同人底稿续校/续补/N0004 写一个同人 宣传向 平民元老向/04 主线待补.txt'
    b=x.read_bytes();assert sha(b)==HASH
    return [b'']+b.splitlines(keepends=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def count(v):return len(''.join(v.decode().split()))
def write(p,data):
    with p.open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(data)
def fields(rows):return [list(r.values())for r in rows]
def same(rows,reference):assert [list(map(str,z))for z in rows]==fields(reference)
def longest(s,y):
    # 二分寻找最长连续匹配，返回归一字符偏移，不输出正文。
    def match(m):
        if not m:return 0,0
        pos={}
        for i in range(len(s)-m+1):pos.setdefault(s[i:i+m],i)
        for j in range(len(y)-m+1):
            at=pos.get(y[j:j+m])
            if at is not None:return at,j
        return None
    top=min(len(s),len(y),16)
    if top==0:return 0,0,0
    lo=0
    while match(top):
        lo=top;top*=2
    while lo+1<top:
        mid=(lo+top)//2
        if match(mid):lo=mid
        else:top=mid
    a,b=match(lo)
    return a,b,lo
def project(body,private):
    import collections,bisect
    lib=private/'library/临高启明同人底稿总集'
    archive=read(lib/'底稿索引.csv')
    s=norm(body.decode());bounds=[];total=0
    for u in body.decode().splitlines():
        total+=len(norm(u));bounds.append(total)
    assert total==len(s)
    hits={s[i:i+8]for i in range(len(s)-7)}
    stats=collections.defaultdict(lambda:[0,0,0,0])
    result=[]
    for r in archive:
        k=r['卷号'];stats[k][0]+=1
        if not r['文件']:continue
        b=(lib/r['文件']).read_bytes()
        assert sha(b)==r['SHA256']
        stats[k][1]+=1
        y=norm(b.decode('utf-8-sig'))
        if not any(y[i:i+8]in hits for i in range(0,len(y)-7,8)):continue
        a,z,m=longest(s,y)
        if m<15:continue
        result.append([CHILD,k,r['原序'],r['篇名'],a,z,m,bisect.bisect_right(bounds,a)+1,bisect.bisect_right(bounds,a+m-1)+1,sha(s[a:a+m].encode()),sha(b)])
        stats[k][2]+=1;stats[k][3]=max(stats[k][3],m)
    return result,stats
SAME={'N0004-52':'五十二至五十四，家庭生活','N0004':'番外，主角秦夕弦','N0004-13':'十三至十八，澄迈战时宣传','N0004-24':'二十四、二十五，初到广州','N0004-55':'五十五至五十九，江南宣传战','2377':'同署，广州火葬舆论','2592':'代序、毛泽东两则及狼牙山五壮士，项目音频四集','S0817':'纪念夸克琼，项目音频一集','2841':'单发稿，另核修订稿对应的2014原序58','2460':'伊瑞尔的日记五题','2460-25':'天津议和六章','2460-30':'回到临高至终于当选十题','S0835':'同人名，祭孔讲话','2349':'交叉署名线索，崔道长质询会','2140':'交叉署名线索，另选','2140-00':'交叉署名线索，另选','2014/58':'2841对应的既制修订本《艾斯爱慕》'}
PRIVATE={'2460-25':'080','2460-30':'082','2841':'040','S0835':'078'}
def vs(s,k,v):
    y=norm(v.decode('utf-8-sig'));a,b,m=longest(s,y)
    return [CHILD,k,sha(v),len(y),a,b,m,sha(s[a:a+m].encode()),SAME[k]]
def compact(text):return ''.join(text.split())
def parse(raw):
    text=re.sub(r'<i class="pstatus">.*?</i>','',raw)
    return compact(html.unescape(re.sub(r'<[^>]+>','',text)))
def threads(path):
    with gzip.open(path,'rb')as fh:
        for line in fh:
            if b'724328'in line:
                doc=json.loads(line)
                if str(doc['tid'])=='724328':return {int(r['pid']):r for r in doc['posts']}
    raise ValueError('缺北朝724328')
def northdata(root):
    b=subprocess.check_output(['git','-C',root,'show',REV+':'+FILE])
    return [b'']+b.splitlines(keepends=True)
def dig(text):return sha(compact(text).encode())
def extra(root,pk):
    if pk in PRIVATE:return (root/'cloud'/PRIVATE[pk]/pk/'02 整理正文.txt').read_bytes()
    if pk=='2014/58':
        lib=root/'library/临高启明同人底稿总集'
        r,=[r for r in read(lib/'底稿索引.csv')if r['卷号']=='2014'and r['原序']=='58'and r['篇名']=='艾斯爱慕']
        b=(lib/r['文件']).read_bytes();assert sha(b)==r['SHA256']
        return b
    raise KeyError(pk)
import sys
if not __debug__:raise SystemExit('须启用断言')
D=Path(__file__).resolve().parent
V,P,N,T,M=map(Path,sys.argv[1:6])
build=__name__=='__assemble__'
def table(name,cols,values):
 path=D/('work-'+name+'-373.csv')
 if build:write(path,[cols.split(),*values])
 same(values,read(path))
a=original(V);n=northdata(N)
m=[b'']+subprocess.check_output(['git','-C',M,'show','d739be8b7104ac65f39880cc9f0e01a2737dcb7a:content/9025/724328.md']).splitlines(keepends=True)
doc=list(threads(T).values())
def headers(x):return [i for i,v in enumerate(x)if ' 于 'in v.decode()and ' 发表了：'in v.decode()]
H=headers(n);MHEAD=headers(m)
assert len(doc)==len(H)
def rangecheck(allrows,heads,head,raw):
 u=allrows.index(head)
 v=heads[heads.index(u)+1]-4;lo=u+2
 if lo<v and '本帖最后由'in allrows[lo].decode():lo+=2
 b=b''.join(allrows[lo:v+1]);t=re.sub(r'^本帖最后由 表情生动泰瑞尔 于 \d{4}-\d+-\d+ [0-9:]+ 编辑','',b.decode())
 if lo in (570,542):
  assert t.count(r'\*')==2
  t=t.replace(r'\*','*')
 assert compact(t)==raw,(lo,v,len(compact(t)),len(raw))
 return lo,v,sha(b)
start=[1,17,39,49,139,163,193,201,215,267,283,331,335,407,527,619,679,779]
sections=[1,2,2,3,4,4,5,5,5,5,6,7,8,9,10,11,12]
idx=[5,7,10,14,15,18,19,23,24,29,32,33,34,35,40,41,42]
receipts=[]
for j,k in enumerate(idx):
 p=doc[k-1];pid=p['pid'];h=H[k-1]
 assert n[h].decode().strip()==AUTHOR+' 于 '+p['post_time']+' 发表了：'
 z=p['content'];t=parse(z)
 u,v,hn=rangecheck(n,H,n[h],t)
 x,y,hm=rangecheck(m,MHEAD,n[h],t)
 i,l=start[j],start[j+1]-2
 raw=b''.join(a[i:l+1])
 assert compact(raw.decode())==t,(k,i,l)
 receipts.append([sections[j],k,pid,p['post_time'],h,u,v,x,y,i,l,len(t),sha(z.encode()),hn,hm,sha(raw),sha(t.encode()),url(h,v)])
assert receipts and len(receipts)==17
receipts=receipts[4:12]
table('sources','原章 帖序 发文号 时间 署名行 北朝起 北朝止 镜像起 镜像止 主线起 主线止 非空白字数 发文HTML指纹 北朝行指纹 镜像行指纹 主线行指纹 去空白指纹 原位',receipts)
raw=b''.join(a[139:334]);lines=['']*139+raw.decode().splitlines(keepends=True)
ed=read(D/'work-quotes-373.csv')
assert len(ed)==25
for r in reversed(ed):
 i,j=int(r['旧行']),int(r['旧位'])-1;x=lines[i]
 assert sha(a[i])==r['原行SHA256含行尾'] and x[j:j+len(r['原字'])]==r['原字'] and r['原字']in '“”"' and r['校后']in ('“','”','')
 lines[i]=x[:j]+r['校后']+x[j+len(r['原字']):]
for x in lines:assert re.fullmatch('(“”)*',re.sub('[^“”"]','',x))
body=''.join(lines).encode()
assert count(body)==10255 and count(raw)==10254 and norm(raw.decode())==norm(body.decode())
base=D/CHILD if build else P/'sources/cloud/text'/CHILD
assert (base/('02 整理正文.txt'if build else'manuscript.txt')).read_bytes()==body
for i,(j,k)in enumerate([(139,192),(193,282),(283,330),(331,333)],1):
 assert (base/('分章'if build else'chapters')/f'{i:03}.txt').read_bytes()==''.join(lines[j:k+1]).encode()
SAME['N0004-29']='原第二十九至三十一章，返程另选'
SAME['N0004-01']='原一至三章，父母同行'
refs=[]
for k in SAME:
 v=extra(V,k)if k in PRIVATE or k=='2014/58'else(P/'sources/cloud/text'/k/'manuscript.txt').read_bytes()
 refs.append(vs(norm(body.decode()),k,v))
table('project','编号 对照号 对照指纹 对照归一字数 选本起点 对照起点 连续相同字数 同文指纹 判断',refs)
print('最长',max(x[6]for x in refs),flush=True)
assert max(x[6]for x in refs)<15
hits,stats=project(body,V)
assert not hits,hits[:2]
table('volumes','卷号 条目数 有文件数 命中数 最长同文',[[k,*v]for k,v in sorted(stats.items())])
print('N0004第四至七章',sum(r[11]for r in receipts),'字，校后',count(body),'字，最长',max(x[6]for x in refs),'总集',sum(v[1]for v in stats.values()),'件')
