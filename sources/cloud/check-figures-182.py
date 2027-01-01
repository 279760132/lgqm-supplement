"""核验第181批末的图位与选本对应关系。无网络请求。"""
import argparse, collections, csv, gzip, hashlib, html, io, json, re, subprocess, unicodedata
from pathlib import Path
from functools import lru_cache

if not __debug__:
    raise SystemExit('校验需要启用断言')
ROOT=Path(__file__).resolve().parent
BASE='e63dd2d59b5cca9506f3890d79bab62b30b0168c'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
RAW='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
TAGS={'2122-02':'068','2481':'047','2701':'015','S0763':'041','S0766':'041','S0794':'042','S0862':'101','S0918':'181'}
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def git(repo,ref,path):return subprocess.check_output(['git','-C',repo,'show',ref+':'+path])
def link(t,i):return 'https://github.com/lzjluzijie/beichao/blob/'+NR+'/content/beichao/'+t+'.md#L'+str(i)
def norm(s):
 return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(re.sub(r'!\[[^\]]*\]\([^)]*\)|<[^>\n]{1,500}>','',s))).casefold())

def check(pub,private=None,north=None,threads=None,rendered=False):
    @lru_cache(None)
    def old(n):return rows(git(pub,BASE,'sources/cloud/'+n+'.csv'))
    @lru_cache(None)
    def thread(t):return git(north,NR,'content/beichao/'+t+'.md').decode().splitlines()
    cat={r['编号']:r['存本SHA256'] for r in old('ready')}
    scope={r['编号']:r['选本SHA256'] for r in old('scope-181')}
    opened={r['编号'] for r in old('text/index')}
    prod={r['编号'] for r in rows(git(pub,BASE,'production/list.csv')) if r['可开始制作']=='是'}
    assert len(prod)==887 and len(scope)==127 and len(opened)==760 and prod==cat.keys()==opened|scope.keys()
    assert all(cat[k]==v for k,v in scope.items()) and scope.keys() & TAGS.keys()=={'S0862','S0918'}
    def data(name,h):
        b=(ROOT/(name+'-182.csv')).read_bytes()
        assert sha(b)==h
        return rows(b)
    figs=data('figures','14d16d102f8a97a9e50d3164b0208d54bdd1ee14ff38487f908e7d1b75bd8fec')
    segs=data('meeting','8b544452c8c24c5292a6e1c9a8a6e1f3708a4c31cd89c0afd441e2284d813a81')
    nums=collections.Counter()
    posts={}
    stored={'2122-02':'068/2122-02/原图.jpg','2481':'046/2481/镜组光路.gif',
            '2701':'160/2701/172033ynfgse8829dos317.jpg','S0918':'181/S0918/原图.png'}
    assert len(figs)==len({r['原图SHA256'] for r in figs})==107 and len(segs)==16
    for r in figs:
        k,t=r['编号'],r['主题号']
        n,j,y=map(int,(r['图序'],r['原行'],r['署名行']))
        key=int(t),int(r['发文号'])
        nums[k]+=1
        h=r['原图SHA256']
        assert nums[k]==n and cat[k]==r['选本SHA256'] and link(t,j)==r['原帖行链']
        stamp=None
        if north:
            ls=thread(t)
            line=ls[j-1]
            assert sha(line.encode())==r['原行SHA256'] and '![' in line
            sig=re.fullmatch(re.escape(r['发文署名'])+r' 于 (\d+-\d+-\d+ \d+:\d+:\d+) 发表了：',ls[y-1])
            assert sig and y<j and not any(l.endswith(' 发表了：') for l in ls[y:j])
            stamp=sig[1]
            if r['图件来源']=='北朝镜像':
                f,=re.findall(r'(?:img/|img%2F)([\da-zA-Z_\.-]+\.(?:jpg|png|gif|jpeg|webp))',line,re.I)
                b=git(north,NR,'img/'+f)
                assert sha(b)==h and len(b)==int(r['字节'])
            else:
                assert (k,j)==('S0862',20) and 'pic1.zhimg.com' in line
        assert posts.setdefault(key,stamp)==stamp
        if private and k in stored:
            assert sha((private/'cloud'/stored[k]).read_bytes())==h
        if k=='S0918':
            q,=[a for a in old('picture-181') if a['编号']==k]
            assert q['SHA256']==h and r['发文号']==q['发文号'] and r['像素']==q['宽']+'×'+q['高']
        if k=='S0794':
            q,=[a for a in old('images-042') if a['编号']==k and int(a['原帖行'])==j]
            assert q['SHA256']==h
        if k=='S0862':
            q,=[a for a in old('images-101') if a['编号']==k and int(a['备份行'])==j]
            assert q['原图SHA256']==h
            if private:
                d=private/'cloud/101/S0862'
                assert sha((d/'图件'/Path(q['原图']).name).read_bytes())==h
                part=(2,5,7,9)[n-1]
                text=(d/'分章'/('%03d.txt'%part)).read_text()
                assert sha((text.strip()+'\n').encode())==q['图文SHA256']
    assert nums=={'S0763':84,'S0766':3,'S0794':12,'S0862':4,'S0918':1,'2481':1,'2701':1,'2122-02':1}
    assert len(posts)==19
    if north:
        parts=[norm(l) for l in thread('715159')[:1094]]
        source=''.join(parts)
        lineof=[i for i,l in enumerate(parts,1) for _ in l]
    offset=collections.Counter()
    for r in segs:
        k=r['编号']
        lab=r['类别']
        seq=r['顺序']
        name=lab+seq
        i,j,n,x,y=map(int,[r[f] for f in ('分件归一起点','原页归一起点','匹配字数','原起行','原止行')])
        assert k=='S0763' and r['选本SHA256']==cat[k] and i==offset[name] and n>0
        offset[name]+=n
        assert r['原帖行链']==link('715159',x)+'-L'+str(y)
        table='chapters-041' if lab=='分章' else 'annex-041'
        row,=[a for a in old(table) if a['编号']==k and a['顺序']==seq]
        assert row['SHA256']==r['分件SHA256']
        if north:
            assert (x,y)==(lineof[j],lineof[j+n-1]) and sha(source[j:j+n].encode())==r['片段SHA256']
        if private or lab=='分章':
            fn='%03d.txt'%int(seq)
            b=(private/'cloud/041/S0763'/lab/fn).read_bytes() if private else git(pub,BASE,'sources/cloud/text/S0763/chapters/'+fn)
            assert sha(b)==row['SHA256']
            w=norm(b.decode())
            assert sha(w[i:i+n].encode())==r['片段SHA256'] and len(w)=={'分章1':6339,'分章2':799,'附录1':466,'附录2':53}[name]
    assert offset=={'分章1':6339,'分章2':799,'附录1':466,'附录2':53}
    if rendered:
        for k,tag in TAGS.items():
            block=(pub/'sources/cloud/ready'/(tag+'.md')).read_text().split('## '+k+'\n',1)[1].split('\n## ',1)[0]
            assert 'figures-182.md' in block and 'figures-182.csv' in block
            if k=='S0763':assert 'meeting-182.csv' in block
            seen=set()
            for r in figs:
                if r['编号']!=k or (k=='S0763' and r['发文号'] in seen):continue
                assert 'PID '+r['发文号'] in block and r['原帖行链'] in block
                seen.add(r['发文号'])
    if threads:
        done=set()
        digest=hashlib.sha256()
        with (gzip.open(threads,'rb') if threads.suffix=='.gz' else threads.open('rb')) as f:
            for b in f:
                digest.update(b)
                if not b.strip():continue
                tr=json.loads(b)
                for p in tr['posts']:
                    key=int(tr['tid']),int(p['pid'])
                    if key in posts:
                        if north:assert p['post_time']==posts[key]
                        done.add(key)
        assert done==posts.keys() and digest.hexdigest()==RAW
    print('第182批基线887项，760项有公开选本，127项仅书目。图位8项107处，发文19次，正文附录定位16段。')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('pub','--private','--north','--threads'):p.add_argument(name,type=Path)
    p.add_argument('--rendered',action='store_true')
    check(**vars(p.parse_args()))
