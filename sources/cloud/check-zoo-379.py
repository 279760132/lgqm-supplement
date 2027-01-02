"""2599 逐帖核对。参数为补遗库 私存根 [北朝库 [北朝发文备份.gz]]。只读离线。"""
from pathlib import Path
import csv,gzip,hashlib,html,io,json,re,subprocess,sys,unicodedata
if not __debug__:raise SystemExit('请启用断言')
PUB='4e7d65b08a8825fd3a5ae7ab0396d714ab0de9ea'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
K='2599'
PIDS=[11979055,11985350,11989619,11993288,11998052,12004059,12004137,12008010,12012741,12016847,12020299,12026898,12030138,12037237,12061716,12079003,12143690,12245122,12246306,12247397]
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def git(p,s):return subprocess.check_output(['git','-C',str(p),'show',s])
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def norm(s):
    s=re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',s)
    return ''.join(c for c in unicodedata.normalize('NFKC',s)if c.isalnum())
def rawcheck(f,posts):
    assert sha(f.read_bytes())=='8014a9db5fc09b3957b2b0f187effd97bb3b636eb69b5d9b69a5be8d2c758d01'
    n=0;results=[];ts={}
    with gzip.open(f,'rb')as stream:
        for line in stream:
            if b'105526'not in line:continue
            topic=json.loads(line)
            for r in topic['posts']:
                if str(r['uid'])!='105526':continue
                n+=1;pid=int(r['pid'])
                if str(topic['tid'])=='762399':ts[pid]=r
                msg=re.sub(r'<blockquote[\s\S]*?</blockquote>','',r['content'])
                t=re.sub(r'\s+','',html.unescape(re.sub('<[^>]*>', '',msg)))
                key=r'[0-9]年的?月'if str(topic['tid'])=='762399'else r'[0-9]年的?月|毛里求斯|五艘船|范·德兰特隆|动物园提案|建设动物园的提案|南宝野生|第二批.*?渡渡鸟'
                if re.search(key,t):results.append(pid)
    assert n==548 and results==[12026898]
    assert [ts[i]['post_time']for i in PIDS]==[r['发表']for r in posts]
    print('北朝原档同署548条与20个发文号核合')
def build(p,v,n=None,raw=None):
    def tab(key):return rows(git(p,PUB+':'+key+'.csv'))
    def small(key):return [r for r in tab('sources/cloud/'+key)if r['编号']==K]
    job,=[r for r in tab('production/list')if r['编号']==K]
    cat,=small('catalog')
    assert job['可开始制作']=='待核'and cat['分类']=='B'
    assert all(job[k]=='未见' for k in ('已生成音频','已制成视频','已上传B站'))
    hits=0
    for f in (v/'records/audio').glob('*'):
        if f.suffix not in ('.json','.csv'):continue
        s=f.read_text(encoding='utf-8-sig')
        assert not any(t in s for t in ['灭绝濒危动物','动物的引进和保护','duyiqun0203','762399',job['版本指纹']])
        if K in s:
            for row in rows(f.read_bytes()):
                for col,x in row.items():
                    if K in x:assert col=='SHA256';hits+=1
    assert hits==7
    d=v/'cloud/011'/K
    b=(d/'02 整理正文.txt').read_bytes()
    assert sha(b)==cat['存本SHA256']and sha(b)[:12]==job['版本指纹']
    chunks=[f.read_bytes()for f in sorted((d/'分章').glob('*.txt'))]
    chapters=small('chapters-011')
    assert len(chapters)==11 and [r['整理SHA256']for r in chapters]==list(map(sha,chunks))
    assert b'\n'.join(chunks)==b
    x=['']+b.decode().splitlines()
    tags={int(r['起行']):r['题名']for r in chapters}
    assert all(x[i]==k for i,k in tags.items())
    assert list(tags.values())=='一 二 三 四 五 六 七 九 十 十一 十二'.split()
    wi=(d/'来源/旧Wiki.txt').read_bytes()
    witness,=[r for r in small('witnesses-011')if r['文件']=='旧页']
    assert sha(wi)==witness['SHA256']
    w=['']+wi.decode().splitlines()
    posts=small('posts-011')
    assert len(posts)==20
    if raw:rawcheck(raw,posts)
    if n:md=['']+git(n,NORTH+':content/beichao/762399.md').decode().splitlines()
    pieces=[];contents=[]
    for r in posts:
        content=(d/'北朝分帖'/(r['序'].zfill(3)+'.txt')).read_bytes()
        assert sha(content)==r['去编辑提示后SHA256']
        contents.append(['']+content.decode().splitlines())
        u=norm(content.decode());pieces.append(u)
        if n:
            low,high=int(r['起行']),int(r['止行'])
            assert sha('\n'.join(md[low:high+1])+'\n')==r['原楼SHA256']
            assert md[low].startswith('duyiqun0203 于 '+r['发表'])
            assert r['编辑']in md[low+2]
            assert norm(''.join(md[low+2:high+1]).split('编辑',1)[1])==u
    work=''.join(norm(s)for i,s in enumerate(x)if i not in tags)
    num=[i for i,s in enumerate(x)if i not in tags for _ in norm(s)]
    assert len(work)==len(num)==37422
    starts=[]
    for j,u in enumerate(pieces,1):
        # 第15帖开头决议年不同，改用同句后面的24字反推段首。
        k=8 if j==15 else 0
        key=u[k:k+24]
        assert work.count(key)==1 and len(key)==24
        starts.append(work.index(key)-k)
    assert starts==sorted(set(starts))and starts[0]==0
    summary=[];diff=[]
    for j,(r,u,o,end)in enumerate(zip(posts,pieces,starts,starts[1:]+[len(work)]),1):
        z=work[o:end];first,last=num[o],num[end-1]
        assert o==num.index(first)and end==len(num)-num[::-1].index(last)
        title=[r['题名']for r in chapters if int(r['起行'])<=last and int(r['止行'])>=first]
        s='归一相同'if u==z else'异文'
        summary.append([j,PIDS[j-1],r['发表'],r['编辑'],r['起行'],r['止行'],first,last,'、'.join(title),s,len(u),len(z),sha(u),sha(z),r['来源']])
    assert [r[0]for r in summary if r[9]=='异文']==[11,12,14,15,16]
    for i,j,m,t,l,c,word,other,reason in [
        (241,11,7,1724,109,114,'你是同志','你对动物','钱水廷询问依据，两版句法不同'),
        (241,11,7,1724,150,150,'动物园也有','我们建设','选择类型与直接提问'),
        (243,11,9,1726,60,65,'野生动物园','半野生动物园','园区类别，保留两版'),
        (257,12,1,1898,180,225,'1637年的月','1637年的月','两版同缺月数'),
        (271,12,1,1898,182,1524,'听起来','类似的店面','北朝另述欧洲也有类似店面'),
        (271,12,1,1898,185,1547,'那个店面','那个店面','后文回合')]:
        assert x[i][l-1:].startswith(word) and norm(x[i])==norm(w[i+16])
        f=contents[j-1][m]
        pos=c-45 if j==12 else c
        assert f[pos-1:].startswith(other)
        if n:assert md[t][c-1:].startswith(other) and f in md[t]
        diff.append([i,l,word,i+16,sha(w[i+16]),sha(x[i]),PIDS[j-1],j,m,pos,t,c,other,sha(f),reason])
    for i in (247,249,253):
        assert '野生动物园'in x[i]
    assert [i for i in (241,243,257,271)if x[i]!=w[i+16]]==[241,243]
    assert all(x[i].translate(str.maketrans('“”','”“'))==w[i+16]for i in [241,243])
    return {'zoo-posts':[['北朝分帖序','发文号','发表','末编','北朝首行','北朝末行','选本起行','选本止行','所涉节号','对照','北朝归一字符','选本归一字符','北朝归一SHA256','选本归一SHA256','来源'],*summary],
            'zoo-variants':[['选本行','选本首位','选本定位','旧页行','旧页行SHA256','选本行SHA256','发文号','北朝分帖序','件内行','件内首位','北朝行','北朝首位','北朝定位','北朝分帖行SHA256','说明'],*diff]}
if __name__=='__main__':
    for k,t in build(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(k+'-379.csv').open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in t],k
    print('379 2599核合十一分件与二十帖，十五帖归一一致，五帖异文。')
