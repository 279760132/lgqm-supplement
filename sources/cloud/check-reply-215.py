"""核对杭州站停职回帖及卡尔拟结局的原页、北朝发文、历史底稿和项目成品。"""
import argparse,csv,gzip,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
from difflib import SequenceMatcher
from urllib.parse import unquote
if not __debug__:raise SystemExit('请启用断言')
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('public',type=Path)
for opt in ['original','private','north','threads','candidate','extract','old-index','cloud-index']:
    cli.add_argument('--'+opt,type=Path)
q=cli.parse_args()
c=q.public/'sources/cloud'
rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
base='3a68a930ec600e978d53f57949f17296d40dcef2'
def h(z):return hashlib.sha256(z if isinstance(z,bytes)else z.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def rows(name):return read((c/name).read_bytes())
def one(records,k):return next(r for r in records if r['编号']==k)
def git(repo,r,f):return subprocess.check_output(['git','-C',repo,'show',r+':'+f])
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(t)).casefold())
def longest(a,b):return SequenceMatcher(None,a,b,autojunk=False).find_longest_match()
def manuscript(k):return(c/'text'/k/'manuscript.txt').read_bytes()
def table(name,digest):
    data=Path(__file__).with_name(name+'-215.csv').read_bytes()
    assert h(data)==digest
    return read(data)
meta=table('reply','e565889e8c7202d27e96d84279c8e1e7b173665b089a570ac25261dc1220844e')
pos=table('positions','e1aefab4f5591f1dcb8ddd70108834cd9846304157d3db2209b255600d8e2c8b')
parents={'2803':'979fab0b34a6c92e1bcd96f0a37d5305d8dee705ceced82f62efd34faaf27bd1','2029':'2c661973e05534bb706635e9dc02ed24b3a87f7c27cec13156206f27e256a76e'}
jobs=read(git(q.public,base,'production/list.csv'))
assert not {r['编号']for r in meta}&{r['编号']for r in jobs}
for m,digest in parents.items():
    job=one(jobs,m)
    assert job['版本指纹']==digest[:12] and job['成品依据']=='项目清单未命中'
    assert all(job[x]=='未见'for x in ('已生成音频','已制成视频','已上传B站'))
    assert ('另署回帖分存'in job['底稿依据'])if m=='2803'else ('另存'in job['底稿依据'])
assert h(manuscript('2803'))==parents['2803']
assert [r['非空白字符']for r in rows('chapters-024.csv')if r['编号']=='2803']==['1467','1136']
assert [r['来源'].split('#')[-1]for r in rows('chapters-024.csv')if r['编号']=='2803']==['L26-L81','L100-L136']
for j in ['S0851','S0162','N0041','N0084','2696']:
    job=one(jobs,j);item=one(rows('ledger-119.csv'),j)
    assert job['已生成音频']==item['项目音频']=='是'
    assert item['选本SHA256']==h(manuscript(j)) and item['选本SHA256'].startswith(job['版本指纹'])
if q.north:
    def page(n):return git(q.north,nr,'content/beichao/'+n+'.md')
    assert [i for i,x in enumerate(page('613300').decode().splitlines(),1)if '3102471267'in x]==[708]
    b=page('635336');assert h(b)=='6fb4120902b0a2b2ad6dbd27456d4953c58b508433e8ab0a0896aa33481e60a6'
    lines=['']+b.decode().splitlines()
    assert lines[460]=='corsola 于 2016-3-22 15:34:08 发表了：' and lines[458]==lines[468]=='---------'
    assert '笛卡尔'in lines[596]
if q.threads:
    with gzip.open(q.threads,'rb')as f:
        t=next(d for line in f if b'8185927'in line and str((d:=json.loads(line))['tid'])=='635336')
    post,=[p for p in t['posts']if str(p['pid'])=='8185927']
    assert post['post_time']=='2016-3-22 15:34:08' and h(post['content'])=='57195bffa85ac386c194db9e57ed9f1553ec8d21fe0988d321c41a82965fdbf1'
    assert '<blockquote'not in post['content']
    plain=[x.strip()for x in re.sub('<[^>]*>','',post['content']).splitlines()if x.strip()]
if q.private:
    lib=q.private/'library/临高启明同人底稿总集'
    refs=read((lib/'底稿索引.csv').read_bytes())
    for name in '全书总表 八部制作清单 八部备份核验 公开稿件 底稿对照 逐集视频 投稿记录'.split():
        f=q.private/'records/audio'/(name+('.json'if name=='投稿记录'else'.csv'))
        t=f.read_text(encoding='utf-8-sig').casefold()
        assert not any(w in t for w in 'kangzhan5 corsola 赵皇上 西华 赵引弓 大图书馆 卡尔 马克思 欧洲精英 凤凰山庄 3102471267'.split())
if q.extract:assert q.original and not q.candidate
vs={}
for r in meta:
    k=r['编号'];m=k.split('-')[0];a=r['署名'];ix=int(r['附录顺序']);by=int(r['旧页署名行'])
    u=r['来源'];di=r['选本SHA256'];ls=list(map(int,r['旧页正文行'].split('、')));tag='024'if m=='2803'else'028'
    ann,=[s for s in rows('annex-'+tag+'.csv')if s['编号']==m and int(s['顺序'])==ix]
    assert u==ann['来源']
    marks=[p for p in pos if p['编号']==k]
    assert [int(p['旧页行'])for p in marks]==[by]+ls
    if q.original:
        path=unquote(u.split('/'+rev+'/')[1].split('#')[0])
        page=git(q.original,rev,path)
        assert h(page)==('ecaabd08ff5ef2b1b795bf53d1631e6a1648d3974ed23b05193e9ca72210cedb'if m=='2803'else'3a7e626846fa348b6d0e0256e06a7a6515103cc48182553f51b56ff4294d37bc')
        z=['']+page.decode().splitlines()
        if m=='2803':
            assert '高级西点'in z[10] and '3102471267'in z[11] and '完结'in z[26]
            assert '郭逸'in z[114] and '钱水协'in z[144] and '带下去'in z[144]
            assert z[139].replace("'''","").strip()=='kangzhan5  ：' and z[141].strip()=='{{Quote|'
            assert z[147].strip()=='}}</div>' and [i for i in range(148,len(z))if z[i].strip()]==[148,154,155,169]
        else:
            assert 'corsola'in z[6] and '635336'in z[7] and '未完结'in z[19]
            assert '最后一个故事'in z[428] and '督工'in z[428] and '辞职'in z[432]
            assert [i for i in range(433,len(z))if z[i].strip()]==[435,437]
        assert [j for j in range(ls[0],ls[-1]+1)if z[j].strip()]==ls
        ss=[]
        for p in marks:
            i=int(p['旧页行']);v=z[i][int(p['起位'])-1:int(p['止位'])]
            assert h(v)==p['片段SHA256'] and h(z[i])==p['旧页行SHA256']
            assert p['来源']==u.split('#')[0]+'#L'+str(i)
            ss.append(v)
        assert ss[0]==a
        clean=('\n\n'.join(ss[1:])+'\n').encode()
        assert h(clean)==di
    if q.extract:
        d=q.extract/k;d.mkdir(parents=True,exist_ok=False);(d/'分章').mkdir()
        for f in ['00 存本.txt','02 整理正文.txt','分章/001.txt']:(d/f).write_bytes(clean)
        with (d/'目录.csv').open('w',encoding='utf-8-sig',newline='')as stream:
            w=csv.writer(stream,lineterminator='\n')
            w.writerow('编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源'.split())
            w.writerow([k,1,r['作品'],1,2*len(ls)-1,r['非空白字符'],di,u])
    if q.candidate or q.extract:
        d=(q.candidate or q.extract)/k
        b=(d/'02 整理正文.txt').read_bytes()
        assert b==(d/'00 存本.txt').read_bytes()==(d/'分章/001.txt').read_bytes()
        part,=read((d/'目录.csv').read_bytes())
    else:
        b=manuscript(k)
        assert b==(c/'text'/k/'chapters/001.txt').read_bytes()
        idx=one(rows('text/index.csv'),k)
        assert idx['署名']==a and idx['选本SHA256']==di
        job=one(read((q.public/'production/list.csv').read_bytes()),k)
        assert len(job['版本指纹'])>=12 and di.startswith(job['版本指纹'])
        part,=[s for s in rows('chapters-215.csv')if s['编号']==k]
    assert part['来源']==u and part['SHA256']==di and part['顺序']=='1' and part['分件名']==r['作品']
    assert h(b)==di and len(''.join(b.decode().split()))==int(r['非空白字符'])
    paras=b.decode().rstrip('\n').split('\n\n')
    assert len(paras)==len(ls)
    vs[k]=norm(b.decode())
    assert len(vs[k])==int(r['归一字数']) and len(paras)==int(r['段数'])
    for p,s in zip(marks[1:],paras):
        assert h(s)==p['片段SHA256'] and b.decode().splitlines()[int(p['选本行'])-1]==s
    if m=='2029':
        assert r['发文PID']=='8185927' and paras[0].startswith('（') and paras[2].endswith('）')
        assert [j for j,x in enumerate(paras[1],1)if x=='•']==[86,91]
        corrected=[paras[0][1:],paras[1].replace('•','·'),paras[2][:-1]]
        if q.threads:assert plain==corrected
        if q.north:assert corrected==[lines[int(p['北朝行'])]for p in marks[1:]]
    if q.private:
        f=q.private/'cloud'/tag/m/'附录'/f'{ix:03}.txt'
        assert h(f.read_bytes())==ann['SHA256']
        assert b==b''.join(f.read_bytes().splitlines(keepends=True)[3 if m=='2803'else 0:])
        ref,=[z for z in refs if z['卷号']==m]
        old=(lib/ref['文件']).read_bytes()
        assert h(old)==ref['SHA256']==('c267a6ca9e295ba692572db4ebb0b059df8f99fc2e2fefd23a11909418dae983'if m=='2803'else'29d414695b95e619685823ecace56734dc0dea7e1a48a3307a163f5325320c59')
        orig=['']+old.decode('utf-8-sig').splitlines()
        assert orig[int(r['总集起行']):]==b.decode().splitlines()
        assert all(orig[int(p['总集行'])]==f.read_text().splitlines()[int(p['附录行'])-1]for p in marks[1:])
        mother=(q.private/'cloud'/tag/m/'02 整理正文.txt').read_bytes()
        assert h(mother)==parents[m] and longest(vs[k],norm(mother.decode())).size==4
v,w=vs.values()
assert [longest(v,norm(manuscript(k).decode())).size for k in ['S0851','S0162','N0041','N0084','2578','2479','2479-02','2479-03']]==[3,4,2,1,3,3,3,4]
assert [longest(w,norm(manuscript(k).decode())).size for k in ['2696','2118','2295','2717']]==[3,6,4,2]
# 任意15字连续相同段都覆盖至少一个以参考稿8n为下标的八字块。
chunks={k:{s[i:i+8]for i in range(len(s)-7)}for k,s in vs.items()}
def overlap(key,s):
    words=chunks[key]
    return any(s[i:i+8]in words for i in range(0,len(s)-7,8))
def compare(f,dig,num,expected):
    assert h(f.read_bytes())==dig
    matches={}
    with f.open(encoding='utf-8')as st:
        for i,r in enumerate(st,1):
            key,t=r.rstrip('\n').split('\t',1)
            for k in vs:
                if overlap(k,t):
                    mm=longest(vs[k],t)
                    if mm.size>=15:matches[k,key]=tuple(mm)
    assert i==num and matches==expected
u='2803-02';d='2029-02'
if q.old_index:
    expected={(u,'L2803/3377'):(0,2629,208),(u,'W赵皇上临危施法力，好西华蹈火离恨天'):(0,2922,208),
              (d,'L2029/2584'):(0,5545,442),(d,'W1635年部分世界著名人物活动情况，并附同人一篇：欧洲精英养成计划'):(0,7930,442),(d,'N635336'):(0,11243,442)}
    compare(q.old_index,'3655199685c82c488bfff614e5124b374a13a349ad0ccdc2eb54155ad568726a',15582,expected)
if q.cloud_index:compare(q.cloud_index,'dcc51ea19bef2507685d2c874bfe560df01bccf023fdef93b659ce68fe3a7495',1501,{})
print('两篇各一件，共735字。复核',','.join(k for k,v in vars(q).items()if v))
