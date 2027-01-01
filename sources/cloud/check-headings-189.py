"""第189批，比对固定提交、存页目录及选本，不下载或输出作品原文。"""
from pathlib import Path
import hashlib,re,html,csv,subprocess,io,unicodedata,json,gzip,argparse
from functools import lru_cache
from urllib.parse import quote
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
ROOT=Path(__file__).resolve().parent
PUB='37f72cb1531393d22d4187d2664ce16df447baeb'
ORIG='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
BASE='https://github.com/lzjluzijie/lgqm/blob/'+ORIG+'/data/wikitext/'
RAW='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def git(root,rev,path):return subprocess.check_output(['git','-C',root,'show',rev+':'+path])
def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(re.sub(r'<[^>\n]{1,1400}>','',s))).casefold())
def read(s,a,b):return norm('\n'.join(s[int(a)-1:int(b)]))
def align(a,b):
    eq=SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks()
    return sum(p.size for p in eq)

def check(pub,src=None,private=None,original=None,north=None,archive=None,threads=None,rendered=False):
    @lru_cache(None)
    def old(name):return rows(git(pub,PUB,'sources/cloud/'+name+'.csv'))
    scope={r['编号']:r for r in old('scope-187')}
    coverage={r['原题']:r for r in old('battle-coverage-187')}
    sources={r['编号']:r for r in old('sources-186')}
    b=(ROOT/'headings-189.csv').read_bytes()
    assert sha(b)=='986d7873bc1a6fbde72cdccdf39d9b0998666ef0a92b904e18be0fb3a8ab4508'
    data=rows(b)
    assert len(data)==41 and len({r['编号']for r in data})==10
    assert len(scope)==132 and {r['原题'] for r in coverage.values()if r['选本'] in scope}=={r['分件名']for r in data if r['编号'].startswith('2178-')}
    @lru_cache(None)
    def book(name):return git(original,ORIG,'data/wikitext/'+name+'.txt').decode().splitlines()
    @lru_cache(None)
    def snapshot(path,h):
        b=path.read_bytes()
        assert sha(b)==h
        return b.decode().splitlines()
    for r in data:
        k,tag,j=r['编号'],r['核稿批次'],r['顺序']
        d=scope[k]
        q,=[q for q in old('chapters-'+tag)if q['编号']==k and q['顺序']==j]
        assert d['选本SHA256']==r['选本SHA256'] and d['核稿批次']==tag and q['SHA256']==r['分件SHA256']
        assert q['分件名']==r['分件名']
        sub=k.startswith('2178-')
        a,b,x,y=map(int,(r['选段首行'],r['选段末行'],r['对照页首行'],r['对照页末行']))
        target=r['署名页所列原帖']
        if sub:
            assert coverage[q['分件名']]['选本']==k
            assert target=='http://tieba.baidu.com/p/3896533911?see_lz=1'
            if original:
                ls=book('元老院的黑历史')
                assert ls[0]=='{{同人作品版权声明}}' and d['署名'] in ls[9] and target in ls[10]
                assert sha(read(ls,x,y).encode())==r['存段归一SHA256']
        else:
            assert target==sources[k]['原帖'] and sources[k]['响应SHA256']==r['存页SHA256']
            if k=='S0922' and original:
                ls=book(d['作品'])
                assert d['署名'] in ls[12] and target in ls[13] and sha(read(ls,x,y).encode())==r['存段归一SHA256']
            if k=='F22-02' and north:
                ls=git(north,NR,'content/beichao/715760.md').decode().splitlines()
                assert ls[9].startswith(d['署名']+' 于 ') and sha(norm(ls[11])[598:].encode())==r['存段归一SHA256']
        if private:
            p=private/'cloud'/tag/k/'分章'/(j.zfill(3)+'.txt')
            assert sha(p.read_bytes())==q['SHA256']
            sel=norm(p.read_text())
            assert len(sel)==int(r['分件归一字数'])
        if (sub and archive) or (not sub and src):
            path=archive if sub else src/('idx'+sources[k]['目录序号']+'.tmp')
            ls=snapshot(path,r['存页SHA256'])
            by,res,lim,foot={'14581':(446,450,441,1772),'20943':(440,444,436,557),'16331':(444,448,440,577)}[r['修订']]
            assert d['署名']in ls[by-1] and target in ls[res-1] and '版权归' in ls[lim-1] and '未经特别声明' in ls[foot-1]
            assert 'wgRevisionId":'+r['修订'] in '\n'.join(ls)
            section=read(ls,a,b)
            assert sha(section.encode())==r['存段归一SHA256'] and len(section)==int(r['存页归一字数'])
            if private:assert align(sel,section)==int(r['顺序匹配字数'])
            if int(r['标题行']):
                anchor=r['存页直达'].split('#')[1]
                toc=ls[int(r['目录行'])-1]
                assert 'tocsection-'+r['目录位置']+'"'in toc and 'href="#'+anchor+'"'in toc
                assert 'id="'+anchor+'"'in ls[int(r['标题行'])-1] and sum(s.count('id="'+anchor+'"') for s in ls)==1
        if rendered:
            block=(pub/'sources/cloud/ready'/(tag+'.md')).read_text().split('## '+k+'\n',1)[1].split('\n## ',1)[0]
            assert all(x in block for x in (r['存页直达'],r['对照页'],target,'headings-189.md','headings-189.csv'))
    if threads:
        digest=hashlib.sha256()
        hits={}
        with (gzip.open(threads,'rb') if threads.suffix=='.gz' else threads.open('rb')) as f:
            for b in f:
                digest.update(b)
                if b'715760'not in b:continue
                t=json.loads(b)
                if str(t['tid'])!='715760':continue
                for p in t['posts']:hits[str(p['pid'])]=p
        assert digest.hexdigest()==RAW and len(hits)==7
        assert hits['10473477']['post_time']=='2017-8-24 17:14:04'
        assert '10474121'in hits['10478731']['content'] and '10474129'in hits['10474271']['content']
        assert all(hits[k]['uid']==hits['10473477']['uid'] for k in ('10474271','10478731'))
        assert not any(re.search('授权|许可|收录|转载|转帖|搬运',p['content'])for p in hits.values())
    print('第189批核合10个达标号、41件。39个母集标题及座谈会小标题，春节供应单列来源。')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for opt in ('pub','--src','--private','--north','--original','--archive','--threads'):p.add_argument(opt,type=Path)
    p.add_argument('--rendered',action='store_true')
    check(**vars(p.parse_args()))
