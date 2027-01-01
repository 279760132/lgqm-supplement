"""第091批末达标书目、两项转载提示及三份缺稿。仅离线读取。"""
import csv,io,sys,re,hashlib,subprocess,runpy
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote
here=Path(__file__).resolve().parent
pr='6f98d4ab9f3a6f711839ca97553491943d619c72'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
wr='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
@lru_cache(None)
def read(root,ver,name):
    return subprocess.check_output(['git','-C',root,'show',ver+':'+name]).decode('utf-8-sig')
def digest(b):return hashlib.sha256(b).hexdigest()
def rows(s):return list(csv.DictReader(io.StringIO(s)))
def by(lines):
    d={r['编号']:r for r in lines}
    assert len(d)==len(lines)
    return d
def run(book,north,pub,private=None):
    def table(n):return rows(read(pub,pr,'sources/cloud/'+n+'.csv'))
    r=by(table('ready')); t=by(table('text/index')); c=by(table('catalog'))
    p=by(rows(read(pub,pr,'production/list.csv')))
    d=by(rows((here/'scope-092.csv').read_text(encoding='utf-8-sig')))
    assert set(r)=={k for k,x in p.items() if x['可开始制作']=='是'}=={k for k,x in c.items() if x['分类']=='A'}
    assert len(r)==780 and len(t)==760 and t.keys()<r.keys() and d.keys()==r.keys()-t.keys()
    for k,x in r.items():
        assert c[k]==x and x['存本SHA256'].startswith(p[k]['版本指纹'])
        assert x['选用范围']==p[k]['底稿范围']
        if k in t:
            assert t[k]['选本SHA256']==x['存本SHA256']
            assert digest(read(pub,pr,'sources/cloud/text/'+k+'/manuscript.txt').encode())==x['存本SHA256']
            continue
        y=d[k];b=y['核稿批次'];a=by(table('release-additions-'+b))[k]
        for col in ('作品','署名','非空白字符','来源'):assert x[col]==y[col]
        assert x['存本SHA256']==y['选本SHA256']==a['选本SHA256']
        assert a['公开范围']==y['公开范围']=='仅公开书目' and not a['正文入口']
        assert a['依据分类']==y['依据分类']
        parts=[z for z in table('chapters-'+b) if z['编号']==k]
        assert str(len(parts))==y['正文分件']==a['分章复验数']
        if private:
            folder=private/'cloud'/b/k
            body=(folder/'02 整理正文.txt').read_bytes()
            pieces=[f.read_bytes()for f in sorted((folder/'分章').glob('*.txt'))]
            assert list(map(digest,pieces))==[w['SHA256'] for w in parts]
            assert body==b''.join(pieces) and digest(body)==y['选本SHA256']
    assert sum(int(y['正文分件'])for y in d.values())==57 and sum(int(y['非空白字符'])for y in d.values())==89157
    evidence=rows((here/'gaps-092.csv').read_text(encoding='utf-8-sig'))
    assert len(evidence)==32
    for y in evidence:
        kind,rev,name,i,j=re.fullmatch(r'https://github.com/lzjluzijie/(lgqm|beichao)/blob/([0-9a-f]{40})/([^#]+)#L(\d+)-L(\d+)',y['固定定位']).groups()
        root,commit={'lgqm':(book,wr),'beichao':(north,nr)}[kind]
        assert rev==commit
        a=read(root,rev,unquote(name)).splitlines()
        assert 1<=int(i)<=int(j)<=len(a)
        assert digest(('\n'.join(a[int(i)-1:int(j)])+'\n').encode())==y['原行段SHA256']
    w=read(book,wr,'data/wikitext/谍影重重.txt').splitlines()
    assert w[1974:2011]==w[2012:2049]
    assert w[1833].endswith(w[1837])and len(w[1837])==39 and w[1835]==w[1839]
    assert [''.join(w).count(x) for x in ['午木','乌木','唯一','睢一']]==[29,1,29,2]
    for k,b in [('2131','036'),('2153','011'),('2796','003')]:
        assert c[k]['分类']=='C' and p[k]['可开始制作']=='否'
        if private:
            data=(private/'cloud'/b/k/'02 整理正文.txt').read_bytes()
            assert digest(data)==c[k]['存本SHA256']
            if k=='2796':
                for j,i in [(224,185),(988,899),(1669,1553),(1675,1559),(1683,1567),(2252,2075),(2506,2319)]:
                    assert w[j-1]==data.decode().splitlines()[i-1]
    flag(book,north,private)
    print('780份选本、760份公开正文、20份书目与32处定位复验通过。'+('另核57件分章和三份缺稿。'if private else''))
def flag(book,north,private):
    def raw(x):return ('\n'.join(x)+'\n').encode()
    def norm(x):return ''.join(c for c in x if c.isalnum()).casefold()
    w=read(book,wr,'data/wikitext/赛德克·巴莱-星拳旗.txt').splitlines()
    assert digest('\n'.join(w).encode())=='f0e20a346f7d21478bda4527093ad9239c5fcb6e1464aec88012d3a61e22eaab'
    prior=['']*135
    for i,j,a in [(1,1,35),(3,5,37),(7,31,41),(33,55,68),(57,57,93),(59,109,95),(111,111,148),(113,129,150),(131,131,167),(133,135,168)]:
        for z in range(i,j+1):
            s=w[a+z-i-1]
            if z in [1,5,7,33,57,59,111,113]:s=re.sub(r'<[^>]+>','',s).strip("='")
            prior[z-1]=s
    assert digest(raw(prior))=='a60c4d7002f0c7beefd77398caae9cf34acc0f33a2daab7e4083d0a12da0ac5d'
    result=prior[4:]
    for i in (129,39):result[i-5:i-2]=[prior[i-1]+prior[i+1]]
    assert digest(raw(result))=='c9d94166986f6bb808b26c7c7a1cca6b7f4ba433aadfef1ffc70e23595425883'
    assert len(''.join(raw(result).decode().split()))==14290
    def topic(n):return read(north,nr,f'content/beichao/{n}.md').splitlines()
    for n,a,b,i,j,total in [(569072,30,78,7,55,5253),(575803,28,80,57,109,6015),(583419,12,124,113,135,2048)]:
        t=topic(n)
        assert t[9].startswith('zkdjmax 于 ') and t[b+1]=='---------'
        clean=''.join(re.sub(r'!?\[([^\]]*)\]\([^)]+\)',r'\1',x)for x in t[a-1:b])
        assert norm(clean)==norm(''.join(prior[i-1:j])) and len(norm(clean))==total
    assert '583419'in topic(575803)[185] and '（下）' in topic(583419)[165]
    if private:
        folder=private/'cloud/092/2800'
        assert (folder/'00 存本.txt').read_bytes()==raw(prior)
        assert (folder/'02 整理正文.txt').read_bytes()==raw(result)
        assert [x.read_bytes()for x in sorted((folder/'分章').glob('*.txt'))]==list(map(raw,[result[:50],result[50:104],result[104:]]))
        q=[raw(prior[:3])]+[raw([topic(n)[i-1].split('![](')[0].strip()]) for n,i in [(569072,14),(575803,20),(569072,160),(569072,234),(569072,252)]]
        assert [x.read_bytes()for x in sorted((folder/'附录').glob('*.txt'))]==q
    print('2800 三帖及两处断行复算通过。')
def byline(north):
    r=runpy.run_path(str(here/'check-rights-087.py'))
    r['who'].clear()
    r['who'].update({'汉家天子使':'汉家天子使','bart':'bart'})
    nums={'汉家天子使':(60,155,10,0,0),'bart':(182,968,55,4,11)}
    hits={k:[]for k in nums}
    for k,n,i,o,c,p,_ in r['examine'](north):hits[k].append((n,i,o,c,p))
    for k,t in hits.items():
        assert (len({u[0]for u in t}),len(t),*[sum(bool(u[i])for u in t) for i in (2,3,4)])==nums[k]
    print('两署名发文及相邻检索统计复验通过。')
if __name__=='__main__':
    many='--byline' in sys.argv
    args=[x for x in sys.argv[1:]if x!='--byline']
    if not __debug__ or len(args)not in (3,4):sys.exit('python3 check-gaps-092.py 原书库 北朝 补遗库 [授权存档] [--byline]')
    run(*map(Path,args))
    if many:byline(Path(args[1]))
