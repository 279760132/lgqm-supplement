"""只读离线复验第102批书目、署名及来源，见 rights-102.md。"""
import unicodedata,sys,re,csv,hashlib,io,subprocess
from pathlib import Path
from urllib.parse import unquote
here=Path(__file__).resolve().parent
pr='8df48ed48b775762c84c27949c998bb889bff7dd'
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
    ready=idx(data('ready'));full=idx(data('text/index'));scope=idx(record('scope-102.csv'))
    allbooks=idx(data('catalog'));prod=idx(table(read(pub,pr,'production/list.csv')))
    assert ready.keys()=={k for k,v in prod.items()if v['可开始制作']=='是'}=={k for k,v in allbooks.items()if v['分类']=='A'}
    assert len(ready)==817 and len(full)==760 and len(scope)==57 and ready.keys()-full.keys()==scope.keys()
    assert sum(int(y['非空白字符'])for y in scope.values())==243961 and sum(int(y['正文分件'])for y in scope.values())==151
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
    print('101末817个开工编号、57项书目及151件目录相符。'+('实存复验通过。' if private else''))
key=re.compile(r'本人.{0,8}授权|欢迎转|随便用|随便转|任意转|可[以供].{0,3}(?:转载|复制|转发|分享)|同意[收转]|许可协议|开源协议|版权所有|版权归|版权声明|未经同意|禁止转载|转载请|转载[请须权]|创作共用|知识共享|自由转载|允许.{0,6}(?:转载|复制|转发|分享|收录)|授权转载|二次发布|获取授权|作者授权|已[授获]权|转载到|转帖到|转至|转载自|原作者同意|不限平台|转载许可|放弃版权|CC[ _-]BY|creativecommons',re.I)
def sourcefiles(scope):
 groups={}
 for x in scope:
  u=x['来源'].split('#')[0]; groups.setdefault(u,[]).append(x['编号'])
 return groups
def run(book,north,mirror,pub,private=None):
    from functools import lru_cache
    check_ready(pub,private)
    hist=table(read(pub,pr,'catalog.csv'))
    cat={x['卷号']:x for x in hist}
    @lru_cache(None)
    def n(i):return read(north,nr,f'content/beichao/{i}.md').splitlines()
    @lru_cache(None)
    def m(i):return read(mirror,sr,f'content/9025/{i:06d}.md').splitlines()
    def page(url):
        return read(book,wr,unquote(url.split('/'+wr+'/')[1].split('#')[0])).splitlines()
    def wiki(k):return page(cat[k]["阅读地址"])
    def same(x,t):return digest('\n'.join(t).encode())==x
    pics=record('illustrations-102.csv')
    images={r['历史原序']:r for r in pics}
    assert len(images)==len(pics)==46
    for r in pics:
        s=page(r['旧页'])
        assert unquote(r['旧页'].split('/')[-1])==r['题名']+'.txt'and same(r['旧页SHA256'],s)
        assert len(re.findall(r'\[\[(?:Image|File|文件|图像):','\n'.join(s),re.I))==int(r['页面内图像标记'])
    assert {i for i,r in images.items() if r['页面内图像标记']=='0'}=={'9','87','112','406'}
    pairs={'S0863':'406','S0864':'87','S0865':'913'}
    records=record('rights-102.csv')
    keys=set('2035 2064 2146 2348 2433 2655 2710 2736 2178-07 2178-64 S0863 S0864 S0865'.split())
    assert len(records)==len(keys) and {x['编号']for x in records}==keys
    for x in records:
        k=x['编号'];u,end=x['来源位置'].split('#L1-L')
        if k in pairs:
            y=images[pairs[k]]
            assert y['题名']==x['来源题名'] and y['题录署名']==x['署名'] and y['旧页']==u
        else:
            y=cat[k.split('-')[0]]
            assert y['作品']==x['来源题名'] and y['作者']==x['署名']
            assert y['阅读地址']==u and y['原底稿SHA256']==x['来源页SHA256']
        w=page(u);b=w[:int(end)]
        assert same(x['来源页SHA256'],w) and x['来源段SHA256']==digest(raw(b))
        assert all(a in '\n'.join(b)for a in x['署名'].split(' / '))
        assert re.findall(r'https?://[^\s\]]+','\n'.join(b))==x['原帖或关联链接'].split()
        for ref in x['北朝帖号及原行和镜像行'].split():
            if k=='S0865':
                assert ref=='759885/752-856/542-596'
                continue
            p,i,j=map(int,ref.split('/'));line=n(p)[i-1]
            assert clean(line)==clean(m(p)[j-1]) and x['来源题名']in line
            if p in (652460,707639):assert x['署名']in line
            if p==613300:assert re.search(r'/p/(\d+)',x['原帖或关联链接'])[1] in line
    w=wiki('2178')
    for title,slots in zip((95,291,300,404,415,542,558,772,783,796),([99,101,103,105,107,109],[295],[304],[408],[419],[546,549],[562],[776],[787],[800])):
        assert w[title-1].startswith('==黑历史')
        assert all(w[i-1].strip() and not w[i-1].startswith('<')for i in slots)
    assert [i for i,x in enumerate(w,1)if '作者：'in x]==[1025,1039,1050,1433,1445]
    assert '解毒'in w[548] and '6/20'in n(707639)[423] and '2017-06-23'in wiki('2736')[19]
    assert '名著改编'in wiki('2348')[23]and '待续'in wiki('2433')[70]and '下回分解'in wiki('2710')[121]
    assert '15250308429'in wiki('2655')[8] and '尚未找到'in wiki('2655')[14]
    word=clean(n(751292)[95])
    assert len(word)==560 and word==clean(m(751292)[83])==clean(''.join(read(book,wr,'data/wikitext/髡事指录.txt').splitlines()[778:798]))
    def old(i):return page(images[str(i)]['旧页'])
    assert '完结'in n(652460)[2089] and not old(406)[26].split('=')[-1].strip()
    assert 'pagebreak'in old(406)[44]and '*'in old(406)[40]
    assert '节选自习珂博客'in old(87)[147]and 'blog.sina.com.cn'in old(87)[151]
    assert '已收入小说设定集'in old(913)[28]and '情节都在图里'in old(913)[301]
    assert n(759885)[751].startswith('adol 于 ')and m(759885)[541].startswith('adol 于 ')
    def files(t,start,end):
        return [(i,z[1])for i,s in enumerate(t,1)if start<=i<=end and(z:=re.search(r'!\[\]\([^)]+/([^/)]+)\)',s))]
    a,b=files(n(759885),752,856),files(m(759885),542,596)
    assert [i for i,_ in a]==[756,768,780,792,800,812,824,836,848]
    assert [i for i,_ in b]==[546,552,558,564,568,574,580,586,592]and [z for _,z in a]==[z for _,z in b]
    assert '知乎'in n(779270)[1313] and '感谢搬运'in n(779270)[1337]and '一天系列'in n(779270)[3]
    assert all(clean(old(112)[i-1])==clean(old(94)[i+12]) for i in (97,99,101,103,105))
    assert [(a,b)for a,b in zip(clean(old(112)[106]),clean(old(94)[119]),strict=True)if a!=b]==[('王','极')]
    scope=record('scope-102.csv')
    hits=[];g=sourcefiles(scope)
    assert len(g)==53
    for u,ids in g.items():
        t=n(int(u.split('/')[-1].split('.')[0]))if 'beichao'in u else page(u)
        hits.extend((ids[0],i)for i,x in enumerate(t,1)if key.search(x)and '同人作品版权声明'not in x)
    assert sorted(hits)==[('2205',3),('2678',3),('N0004-55',888)]
    print('13项来源、46份图文条目、53份既有来源及九图同名定位核验通过。')
    extra=record('rights-names-102.csv')
    prior_names={x['署名']for b in ('100','101')for x in table(read(pub,pr,f'sources/cloud/rights-names-{b}.csv'))}
    assert len(extra)==11 and len(prior_names|{x['署名']for x in extra})==102
    if '--byline'in sys.argv:
        import runpy
        prior=next(p for p in (here/'check-rights-100.py',pub/'sources/cloud/check-rights-100.py')if p.is_file())
        assert digest(prior.read_bytes())=='b5f01390a8fa6f4340acae12fcd3cc698e55c7ca49dafc0a8edd11b8b9e9b181'
        scan=runpy.run_path(str(prior))['inspect']
        assert list(scan(north,[x['署名']for x in extra]))==[list(x.values())for x in extra]
        print('增量11个署名定位摘要相符。')
if __name__=='__main__':
    args=[Path(p)for p in sys.argv[1:]if p!='--byline']
    if len(args)not in (4,5)or not __debug__:raise SystemExit('python3 check-rights-102.py 原书库 北朝库 同源北朝镜像 补遗库 [授权存档] [--byline]')
    run(*args)
