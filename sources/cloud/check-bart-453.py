"""核查同题前帖和梧州篇，只核公开引用及可选镜像。"""
import argparse,csv,gzip,hashlib,html,json,re,subprocess,unicodedata
from pathlib import Path
from difflib import SequenceMatcher
ROOT=Path(__file__).resolve().parent
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
K='S0670'
H='e15e381182399662228f0602de3cf8d431f1142366fedfe8c49fffd876009dc1'
F='efe8cab2034e9516b9ea93110b12b1614bab7a714845119382c8a79651f9a10f'
RANGES=[(10,12,16,'学校及家世'),(20,22,22,'说明由作者自转'),(26,28,38,'杜雯点名'),(42,44,44,'原帖号'),(48,50,58,'答问及离校'),(68,76,76,'解释父亲称谓'),(80,82,92,'返家及作业'),(96,98,102,'陆五出现'),(106,108,112,'陆五跟踪'),(116,118,132,'陆五设想及图书馆谈话'),(136,138,138,'作者自谦'),(154,156,156,'导向同题帖')]
MORE=[(10,12,34,'驻梧州实习回叙'),(72,74,102,'吴强出场'),(108,110,138,'吴强与巡逻员'),(864,866,880,'尾声及完字')]
LINK=[(148,150,156,'尚羽设定及同题修改版')]
POSTS={'744251':RANGES,'744847':MORE,'752271':LINK}
def uri(t,i,z):
    return f'https://github.com/lzjluzijie/beichao/blob/{NR}/content/beichao/{t}.md#L{i}-L{z}'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def read(f):
    with f.open(encoding='utf-8-sig')as p:return list(csv.DictReader(p))
def only(f,k):r,=[q for q in read(f)if q['编号']==k];return r
def packed(n,a,z):return ('\n'.join(n[a:z+1])+'\n').encode()
def old(n):
    return ('\n\n'.join(n[i] for j,a,z,t in RANGES if j in (10,26,48,80,96,106,116)for i in range(a,z+1,2))+'\n').encode()
def frames(path):
    return {t:['']+subprocess.check_output(['git','-C',path,'show',NR+f':content/beichao/{t}.md']).decode().splitlines()for t in POSTS}
def fixed(n,source):
    with gzip.open(source,'rb')as f:
        out={}
        for line in f:
            if not any(t.encode()in line[:1100]for t in POSTS):continue
            doc=json.loads(line);t=str(doc['tid'])
            if t in POSTS:out[t]=doc
            if len(out)==3:break
    assert len(out)==3 and out['744251']['author']==out['744847']['author']
    uid=out['744251']['author']
    for t,rs in POSTS.items():
        lines=n[t];doc=out[t]
        idx=dict(zip([i for i,u in enumerate(lines)if '于 'in u and '发表了：'in u],doc['posts'],strict=True))
        if t=='744251':assert [i for i in idx if idx[i]['uid']==uid]==[r[0]for r in rs]
        for j,a,z,mode in rs:
            x=idx[j]
            assert x['uid']==uid and lines[j]=='bart 于 '+x['post_time']+' 发表了：'
            target={('744251',42):'https://tieba.baidu.com/p/5601351265',('744251',154):uri('744847',10,880),('752271',148):'https://tieba.baidu.com/p/5614157341'}.get((t,j),'')
            yield [K,t,x['pid'],x['post_time'],j,a,z,mode,sha(x['content']),sha(packed(lines,a,z)),uri(t,j,z),target]
def pairs(first,p,v):
    a=norm(first.decode());assert len(a)==1994
    c=p/'sources/cloud'
    for key in ('S0670','2335','2440','2330','2051','2579','S0834','2341','2212'):
        if key in ('2341','2212'):
            if str(v)=='-':continue
            path=v/'cloud'/('030'if key=='2341'else'036')/key/'02 整理正文.txt'
        else:path=c/'text'/key/'manuscript.txt'
        r=only(c/'catalog.csv',key);b=path.read_bytes();assert sha(b)==r['存本SHA256']
        y=norm(b.decode());x,j,n=SequenceMatcher(None,a,y,autojunk=False).find_longest_match()
        yield [K,key,r['作品'],len(a),len(y),x,j,n,F,sha(b)]
def verify(v,p,north,threads):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud';cur=only(c/'catalog.csv',K)
    assert cur['分类']=='A'and cur['存本SHA256']==H
    assert only(p/'production/list.csv',K)['版本指纹']in [H,H[:12]]
    f=c/'text'/K;main=(f/'manuscript.txt').read_bytes()
    assert sha(main)==H and len(''.join(main.decode().split()))==13190
    part=sorted((f/'chapters').glob('*.txt'));assert len(part)==6 and b''.join(x.read_bytes()for x in part)==main
    r,=[u for u in read(c/'annex-025.csv')if u['编号']==K and u['顺序']=='2']
    assert r['SHA256']==F and r['非空白字符']=='2298'
    for key,h in [('compare', '39f903bb785919d3c6867f06895cbd48b4c2567ecfce91d200ebe6e76f9ca850'), ('posts', '14152b58cc3bdc1e431d60ea7d1f0ea27c4958bbeb888f000ecbdd39b2b1d04f')]:
        assert sha((ROOT/f'bart-{key}-453.csv').read_bytes())==h
    a=read(ROOT/'bart-posts-453.csv');vs=read(ROOT/'bart-compare-453.csv')
    assert len(a)==17 and len(vs)==9
    front=None
    if str(v)!='-':
        front=(v/'cloud/025/S0670/附录/002.txt').read_bytes()
        assert sha(front)==F and len(''.join(front.decode().split()))==2298
    if north:
        n=frames(north);front=old(n['744251']);assert sha(front)==F
        assert '5601351265'in n['744251'][44] and '744847'in n['744251'][156]
        assert '5614157341'in n['752271'][154]and '修改版'in n['752271'][154]
        assert all('陆五'not in u for u in n['744847'])and n['744847'][880]=='（完）'
        for r in a:
            assert sha(packed(n[r['北朝主题']],int(r['起行']),int(r['止行'])))==r['行段SHA256']
    if threads:
        assert north and [list(u.values())for u in a]==[list(map(str,t))for t in fixed(n,threads)]
    if front:
        data=[list(map(str,t))for t in pairs(front,p,v)]
        assert [list(u.values())for u in vs[:len(data)]]==data
    print('S0670 核公开六件13190字；025附录002单存2298字。','原位17帖。'if north else'','PID核合。'if threads else'')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('--north',type=Path);a.add_argument('--threads',type=Path)
    q=a.parse_args();verify(q.private,q.public,q.north,q.threads)
