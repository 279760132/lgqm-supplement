"""第087批署名与跨站转载复核。只读本地北朝备份、原书库两个Git对象。"""
import csv, hashlib, re, subprocess, sys, tarfile, unicodedata
from pathlib import Path
from urllib.parse import quote,unquote
from functools import lru_cache
here=Path(__file__).resolve().parent
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
wr='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
names={
'S0418-01、S0418-14':['薛定谔的猫DoA'],
'N0004-55':['表情生动泰瑞尔','千里之眼伊利丹','大主教黎塞留'],
'S0834':['bart','举个栗子','Bart尚2'],
'2634':['清源'],
'S0836':['人畜无害小白免','梦回汉唐我为尊'],
'S0837':['波尔布特','super1854'],
'S0796':['雪甲午耻','wergonull','狂热祭司','Bart尚2','魔鬼慈善家','黯月随风'],
'2369':['三俗皇帝'],
'2288':['夏秋'],
'S0848':['TSHT2012'],
'S0849':['米哈伊尔诺维奇'],
'S0850':['TSHT2011','为了吃饭，前进']}
authors=list(dict.fromkeys(a for group in names.values() for a in group))
def norm(x):return unicodedata.normalize('NFKC',x).casefold().strip()
who={norm(a):a for a in authors}
term=re.compile(r'转载|转贴|转帖|转发|转到|转上|转去|转走|转出|转我|转文|转载权|轉載|轉發|轉貼|轉帖|可转|以转|随便转|随意转|自由转|欢迎转|禁转|谢绝转|勿转|请转|发到|发去|上维基|维基百科|wiki|灰机|版权|授权|收录|收进|收人同人|收入同人|录入|录进|电子书|结集|合集|出版|搬运|搬到|侵权|注明出处|保留署名|著作权|公众号|改编|采纳|采用|拿去|随便用|随便改|随意用|随意改|自由使用|注明来源|传播权|外传|分发|cc[- ]?by|creative commons|知识共享|商用|版税|稿费|署名权|禁止复制|谢绝|无偿使用|改改用|随便吧|转至|跨站|他站|独家|作者同意|补充它|禁止摘|原帖链接')
header=re.compile(r'(.+?) 于 \d{4}-\d+-\d+ \d+:\d+:\d+ 发表了：')
def archive(repo):
    p=subprocess.Popen(['git','-C',repo,'archive',nr,'--','content/beichao'],stdout=subprocess.PIPE)
    with tarfile.open(fileobj=p.stdout,mode='r|')as tar:
        for f in tar:
            if f.isfile() and f.name.endswith('.md'):
                yield Path(f.name).stem,tar.extractfile(f).read().decode('utf-8-sig').splitlines()
    if p.wait()!=0:raise RuntimeError('北朝固定版本不可读')
def examine(repo):
    for n,ls in archive(repo):
        hs=[(i,m[1]) for i,s in enumerate(ls)if (m:=header.fullmatch(s))]
        for j,(i,a) in enumerate(hs):
            k=who.get(norm(a))
            if not k:continue
            end=hs[j+1][0] if j+1<len(hs) else len(ls)
            def hits(x,y,quoted=False):
                return [l+1 for l in range(x,y)if ls[l].lstrip().startswith('>')==quoted and term.search(norm(ls[l]))]
            own=hits(i+1,end)
            cite=hits(i+1,end,True)
            prev=hits(hs[j-1][0]+1,i) if j and norm(hs[j-1][1])!=norm(a)else []
            yield k,n,i+1,own,cite,prev,ls
pr='472e1ddefdb6ae73159000c8bc04ea54e4af92ca'
def sha(b):return hashlib.sha256(b).hexdigest()
def summaries(repo):
    d={k:[] for k in authors}
    for k,n,i,o,c,p,_ in examine(repo):
        d[k].append((n,i,o,c,p))
    for a,ls in d.items():
        yield ['、'.join(k for k,v in names.items() if a in v),a,str(len({r[0]for r in ls})),str(len(ls)),
               *[str(sum(bool(r[i]) for r in ls)) for i in [2,3,4]],sha(''.join(f'{n}:{i}:{o}:{c}:{p}\n' for n,i,o,c,p in sorted(ls)).encode())]
@lru_cache(None)
def lines(repo,rev,f):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+f]).decode('utf-8-sig').splitlines()
def get(url,north,book):
    for short,repo,rev,sub in [('beichao',north,nr,'content/beichao/'),('lgqm',book,wr,'data/wikitext/')]:
        head=f'https://github.com/lzjluzijie/{short}/blob/{rev}/{sub}'
        if url.startswith(head):
            f,anchor=url[len(head):].split('#L')
            i,j=map(int,anchor.split('-L'))
            ls=lines(repo,rev,sub+unquote(f))
            assert 1<=i<=j<=len(ls)
            return sha(('\n'.join(ls[i-1:j])+'\n').encode())
    raise ValueError(url)
def scope(pub):
    def table(f):return list(csv.DictReader(lines(pub,pr,'sources/cloud/'+f)))
    ready={r['编号']:r for r in table('ready.csv')}
    text={r['编号']:r for r in table('text/index.csv')}
    ids=set(ready)-set(text)
    assert ids=={k for group in names for k in group.split('、')}
    assert set(text)<=set(ready)
    assert all(r['选本SHA256']==ready[k]['存本SHA256'] for k,r in text.items())
    releases={};annex={}
    for batch in ['077','078','079','080','081','082','083','085','086']:
        for r in table('release-additions-'+batch+'.csv'):
            k=r['编号']
            if k in ids:
                assert r['公开范围']=='仅公开书目' and r['选本SHA256']==ready[k]['存本SHA256']
                releases[k]=r
        for r in table('annex-'+batch+'.csv'):
            k=r['编号']
            if k in ids:annex[k,r['顺序']]=r
    assert set(releases)==ids
    assert all(int(r['附录复验数'])==sum(kk==k for kk,_ in annex)for k,r in releases.items())
    return releases,annex
def run(north,book,pub):
    releases,annex=scope(pub)
    with (here/'rights-087.csv').open(encoding='utf-8-sig')as f:rows=list(csv.DictReader(f))
    found=set()
    for row in rows:
        k=row['编号'];r=releases[k]
        for column in ['作品','署名','选本SHA256']:assert row[column]==r[column]
        assert row['原行段SHA256']==get(row['固定定位'],north,book)
        if row['附录序号']:
            key=k,row['附录序号'];a=annex[key]
            assert key not in found and a['来源']==row['固定定位'] and a['分件名']==row['核查点']
            found.add(key)
    assert found==set(annex) and {r['编号'] for r in rows}==set(releases)
    with (here/'rights-names-087.csv').open(encoding='utf-8-sig')as f:s=list(csv.reader(f))[1:]
    assert s==list(summaries(north))
    print(f'086末仅书目{len(releases)}项，附录{len(annex)}件，来源{len(rows)}段，署名与候选别名{len(s)}组复核通过')
if __name__=='__main__':
    if len(sys.argv)!=4 or not __debug__:sys.exit('python3 check-rights-087.py 北朝备份 原书库 补遗库')
    run(*sys.argv[1:])
