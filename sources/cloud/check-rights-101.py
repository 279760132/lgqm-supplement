"""只读离线复验第101批书目、署名及来源，见 rights-101.md。"""
import unicodedata,sys,re,csv,hashlib,io,subprocess
from pathlib import Path
from urllib.parse import unquote
here=Path(__file__).resolve().parent
pr='b1206769b310196eff6f66fba7f2f355d907902d'
wr='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
sr='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def digest(b):return hashlib.sha256(b).hexdigest()
def git(root,*args):return subprocess.check_output(['git','-C',root,*args])
def read(root,rev,f):return git(root,'show',rev+':'+f).decode('utf-8-sig')
def table(s):return list(csv.DictReader(io.StringIO(s)))
def record(file):return table((here/file).read_text(encoding='utf-8-sig'))
def raw(t):return ('\n'.join(t)+'\n').encode()
def clean(x):return ''.join(c for c in x if c.isalnum()).casefold()
def nm(t):return unicodedata.normalize('NFKC',t).casefold().strip()
def check_ready(pub,private):
    def data(name):return table(read(pub,pr,'sources/cloud/'+name+'.csv'))
    def idx(a):
        d={r['编号']:r for r in a}
        assert len(d)==len(a)
        return d
    ready=idx(data('ready'));full=idx(data('text/index'));scope=idx(record('scope-101.csv'))
    allbooks=idx(data('catalog'));prod=idx(table(read(pub,pr,'production/list.csv')))
    assert ready.keys()=={k for k,v in prod.items()if v['可开始制作']=='是'}=={k for k,v in allbooks.items()if v['分类']=='A'}
    assert len(ready)==814 and len(full)==760 and len(scope)==54 and ready.keys()-full.keys()==scope.keys()
    assert sum(int(y['非空白字符'])for y in scope.values())==241742 and sum(int(y['正文分件'])for y in scope.values())==139
    for k,y in ready.items():
        assert y==allbooks[k]and y['选用范围']==prod[k]['底稿范围']
        assert y['存本SHA256'].startswith(prod[k]['版本指纹'])and prod[k]['版本指纹']
        if k in full:
            assert y['存本SHA256']==full[k]['选本SHA256']
            continue
        x=scope[k];b=x['核稿批次'];a=idx(data('release-additions-'+('098'if k=='F19'else b)))[k]
        assert x['选本SHA256']==a['选本SHA256']==y['存本SHA256']
        assert x['公开范围']==a['公开范围']=='仅公开书目'and not a['正文入口']
        assert a['依据分类']==x['依据分类']
        assert all(y[f]==x[f]for f in ['作品','署名','来源','非空白字符'])
        chapters=[r for r in data('chapters-'+b) if r['编号']==k]
        assert str(len(chapters))==x['正文分件']==a['分章复验数']
        if private:
            d=private/'cloud'/b/k
            contents=[p.read_bytes()for p in sorted((d/'分章').glob('*.txt'))]
            assert list(map(digest,contents))==[r['SHA256']for r in chapters]
            assert b''.join(contents)==(d/'02 整理正文.txt').read_bytes()
            assert digest(b''.join(contents))==x['选本SHA256']
    print('100末814个开工编号、54项书目及139件目录相符。'+('实存复验通过。' if private else''))
def run(book,north,mirror,pub,private=None):
    from functools import lru_cache
    check_ready(pub,private)
    hist=table(read(pub,pr,'catalog.csv'))
    cat={x['卷号']:x for x in hist}
    @lru_cache(None)
    def n(i):return read(north,nr,f'content/beichao/{i}.md').splitlines()
    @lru_cache(None)
    def m(i):return read(mirror,sr,f'content/9025/{i:06d}.md').splitlines()
    items={x['编号']:x for x in record('rights-101.csv')}
    assert set(items)==set('2703 2784 2786 2861 2866 2867 2188 2729 S0861 S0862'.split())
    @lru_cache(None)
    def wiki(k):
        return read(book,wr,unquote(cat[k]['阅读地址'].split('/'+wr+'/')[1])).splitlines()
    for k,x in items.items():
        url,lines=x['来源位置'].split('#L')
        a,b=map(int,lines.split('-L'))
        if k.startswith('S'):
            w=n(729248)
            assert url==f'https://github.com/lzjluzijie/beichao/blob/{nr}/content/beichao/729248.md'
            assert x['作品']in w[127 if k=='S0861'else 3]
            assert w[125 if k=='S0861'else 9].startswith(x['署名']+' 于 ')
            assert x['北朝帖号及原行和镜像行']==('729248/126-144/104-122' if k=='S0861' else '729248/4-88/4-66')
        else:
            w=wiki(k)
            assert a==1 and url==cat[k]['阅读地址'] and cat[k]['作品']==x['作品']
            assert x['署名']==cat[k]['作者'] and x['署名']in '\n'.join(w[:b])
            assert x['来源页SHA256']==cat[k]['原底稿SHA256']
            assert re.findall(r'https?://[^\s\]]+','\n'.join(w[:b]))==x['原帖或关联链接'].split()
            for part in x['北朝帖号及原行和镜像行'].split():
                post,i,j=map(int,part.split('/'))
                z=n(post)[i-1]
                assert clean(z)==clean(m(post)[j-1])
                if post==613300:assert re.search(r'/p/(\d+)',x['原帖或关联链接'])[1] in z
                elif i in (320,1568):assert k=='2729'and 'scatfish'in z
                else:assert x['作品'] in z and x['署名'] in z
        assert x['来源段SHA256']==digest(raw(w[a-1:b]))
        assert x['来源页SHA256']==digest('\n'.join(w).encode())
    assert '2298959342'in wiki('2703')[14] and wiki('2703')[146].strip('=')in wiki('2703')[14]
    assert '崇祯琼事实录'in wiki('2703')[164]
    assert '不当内容声明'in wiki('2188')[1] and '作者'in wiki('2188')[107]
    assert '持续'in wiki('2729')[150]and '3892344'in '\n'.join(wiki('2245')[:20])
    assert '3910058'in wiki('2729')[9]
    assert 'WIKI'in n(104615)[1225]and 'WIKI'in n(601568)[3505]
    for t,p,q in [(104615,1238,1148),(601568,3518,3138)]:
        assert '随便用'in n(t)[p-1]and clean(n(t)[p-1])==clean(m(t)[q-1])
    assert '盗泉子'in wiki('2916')[162]
    assert '白学佳在临高' in n(729248)[13] and '31634322' in wiki('2641')[16]
    assert 'bonex'in wiki('2043')[9]and 'ziming zhang'in wiki('2043')[15]and 'ziming zhang' in wiki('2641')[15]
    t=n(729248)
    assert items['S0862']['原帖或关联链接']in t[113]
    assert [i for i,x in enumerate(t[:88],1)if '![]('in x]==[20,26,42,60]
    assert [i for i in range(130,145)if t[i-1].strip()]==list(range(130,145,2))
    for i,j in [(4,4),(5,5),(10,10),(14,14),(88,66)]+[(i,i-22)for i in range(126,145,2)]:
        assert clean(t[i-1])==clean(m(729248)[j-1])
    old=table(read(pub,pr,'sources/cloud/rights-names-100.csv'))
    extra=record('rights-names-101.csv')
    names=[nm(r['署名'])for r in old+extra]
    assert len(names)==len(set(names))==91
    compare={r['作者']+' '+r['卷号']:r for r in hist if '/data/wikitext/'in r['阅读地址']and any(a in nm(r['作者'])for a in names)}
    assert len(compare)==233
    key=re.compile('欢迎(转载|转发)|转发请|授权给|转载请|转载须|注明.{0,4}(转载|作者|原帖)|禁[止转].{0,4}(录入|授权|转载)|拒绝转载|不许转载|同意转载|[可许].{0,4}收录|许可协议|开放许可|创作共用|本站原创|注明出处|著作权归|版权归|禁止用|版权所有|不得转载|自由传播|可[以供].{0,3}(转载|转发)|随意转|任意转|二次发布|整理到|放弃版权|CC[ _-]BY|creativecommons',re.I)
    hits=[]
    for y in compare.values():
        w=read(book,wr,unquote(y['阅读地址'].split('#')[0].split('/'+wr+'/')[1])).splitlines()
        hits.extend((y['卷号'],i)for i,x in enumerate(w,1)if key.search(x))
    assert sorted(hits)==[('2072',3),('2205',3),('2217',3),('2377',115),('2525',57),('2549',3),('2678',3),('2814',1421)]
    print('八份旧页、两处作者帖及233份关联旧页复核通过。')
    if '--byline'in sys.argv:
        import runpy
        prior=next(p for p in (here/'check-rights-100.py',pub/'sources/cloud/check-rights-100.py')if p.is_file())
        assert digest(prior.read_bytes())=='b5f01390a8fa6f4340acae12fcd3cc698e55c7ca49dafc0a8edd11b8b9e9b181'
        scan=runpy.run_path(str(prior))['inspect']
        assert list(scan(north,[x['署名']for x in extra]))==[list(x.values())for x in extra]
        print('增量11个署名定位摘要相符。')
if __name__=='__main__':
    args=[Path(p)for p in sys.argv[1:]if p!='--byline']
    if len(args)not in (4,5)or not __debug__:raise SystemExit('python3 check-rights-101.py 原书库 北朝库 同源北朝镜像 补遗库 [授权存档] [--byline]')
    run(*args)
