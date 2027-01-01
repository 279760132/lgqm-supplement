"""只读离线复验第100批署名追溯与二十一项历史来源，见 rights-100.md。"""
import tarfile,unicodedata,sys,re,csv,hashlib,io,subprocess
from pathlib import Path
from urllib.parse import unquote
here=Path(__file__).resolve().parent
pr='3a397621a464429dc1c517c46201f69a380679c5'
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
def inspect(north,aliases,report=None):
    who={nm(a):a for a in aliases}
    key=re.compile(r'转载|转贴|转帖|转发|转去|转走|转吧|轉載|轉貼|轉帖|轉發|可转|随意.{0,3}转|欢迎.{0,3}转|版[权權]|著作[权權]|作者同意|征得同意|[授受][权權]|许可协议|知识共享|无偿|公有领域|放弃.{0,4}权|创作共用|无需.{0,6}同意|不必.{0,6}同意|署名.{0,6}可|注明.{0,6}可|注明.{0,3}(作者|原帖|出处)|自由.{0,3}(使用|传播|转发|发布|转贴|取用)|原文链接|保留.{0,4}署名|标明.{0,3}(原作|原帖|作者|出处)|仅供转载|禁止.{0,4}(复制|传播|分享)|外站.{0,3}发|不许搬|可搬|搬运|收录|收入.{0,4}合集|可自由|可随意|随便转|转到|转至|轉至|收入[百維维]|任意转|转载请|发到别|传到别|搬到|搬去|存档请|授权给|复制传播|让渡|开放授权|无须许可|非商业|非商用|公共领域|开源协议|引述请|引用请|允许.{0,4}(传播|使用|公开|刊登|放出)|随便.{0,3}(用|发|拿)|爱转|自取|社交平台|免费.{0,5}(授权|转|使用)|商业使用|用于商业|授权范围|本站|搬出|以外.{0,3}(网站|论坛)|个人.{0,3}网站|转载权|可以.{0,3}(转发|复制|转载|收录|发布|发往|转引)|本人同意|同人授权|跨站|公共许可|知识共享|原文出处|权利保留|永久免费|自愿放弃|自便|随意.{0,5}转载|另行同意|只供阅读|非营利|拒绝收录|无须授权|勿传|勿转|禁转|不得.{0,5}(搬|转|传|登|复制)|欢迎.{0,5}(分享|复制|转发|收录|转载)|转发.{0,3}自由|转登|二次发布|重发.{0,4}同意|采用自由|自由许可|原作者许可|禁止改编|允许传播|署名协议|保留作者|未经本人|非盈利用途|非营利用途|放弃著作权|授权转载|开放许可|共享协议|谢绝.{0,3}(收录|转载)|转载请注明|不得改编|copyleft|creative commons|\bcc0\b|cc[ -]?by')
    head=re.compile(r'(.+?) 于 \d{4}-\d+-\d+ \d+:\d+:\d+ 发表了：')
    log={a:[]for a in aliases}
    p=subprocess.Popen(['git','-C',north,'archive',nr,'--','content/beichao'],stdout=subprocess.PIPE)
    with tarfile.open(fileobj=p.stdout,mode='r|')as archive:
        for f in archive:
            if not f.isfile()or not f.name.endswith('.md'):continue
            t=archive.extractfile(f).read().decode('utf-8-sig').splitlines()
            n=Path(f.name).stem
            hs=[(i,m[1])for i,x in enumerate(t)if(m:=head.fullmatch(x))]
            for j,(start,byline)in enumerate(hs):
                a=who.get(nm(byline))
                if not a:continue
                end=hs[j+1][0]if j+1<len(hs)else len(t)
                def hits(start,end,quoted=False):
                    return [i+1 for i in range(start,end)if t[i].lstrip().startswith('>')==quoted and key.search(nm(t[i]))]
                own=hits(start+1,end);cite=hits(start+1,end,True)
                prior=hits(hs[j-1][0]+1,start)if j and nm(hs[j-1][1])!=nm(byline)else []
                log[a].append((n,start+1,own,cite,prior))
                if report:report(a,n,t,start+1,own,cite,prior,key)
    if p.wait()!=0:raise RuntimeError('北朝固定版本不可读')
    for a,items in log.items():
        d=digest(''.join(f'{n}:{i}:{o}:{c}:{p}\n'for n,i,o,c,p in sorted(items)).encode())
        yield [a,str(len({x[0]for x in items})),str(len(items)),*[str(sum(bool(x[i])for x in items))for i in (2,3,4)],d]
def check_ready(pub,private):
    def data(name):return table(read(pub,pr,'sources/cloud/'+name+'.csv'))
    def idx(a):
        d={r['编号']:r for r in a}
        assert len(d)==len(a)
        return d
    ready=idx(data('ready'));full=idx(data('text/index'));scope=idx(record('scope-100.csv'))
    allbooks=idx(data('catalog'));prod=idx(table(read(pub,pr,'production/list.csv')))
    assert ready.keys()=={k for k,v in prod.items()if v['可开始制作']=='是'}=={k for k,v in allbooks.items()if v['分类']=='A'}
    assert len(ready)==809 and len(full)==760 and len(scope)==49 and ready.keys()-full.keys()==scope.keys()
    assert sum(int(y['非空白字符'])for y in scope.values())==227041 and sum(int(y['正文分件'])for y in scope.values())==131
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
    print('099末809个开工编号、49项书目及131件目录相符。'+('实存复验通过。' if private else''))
def run(book,north,mirror,pub,private=None):
    from functools import lru_cache
    from difflib import SequenceMatcher
    check_ready(pub,private)
    hist=table(read(pub,pr,'catalog.csv'))
    cat={x['卷号']:x for x in hist}
    @lru_cache(None)
    def n(i):return read(north,nr,f'content/beichao/{i}.md').splitlines()
    @lru_cache(None)
    def m(i):return read(mirror,sr,f'content/9025/{i:06d}.md').splitlines()
    items=record('rights-100.csv')
    assert len({r['编号'] for r in items})==len(items)==21
    t={};pairs=links=0
    for r in items:
        k=r['编号'];x=cat[k]
        assert (x['作品'],x['作者'])==(r['作品'],r['旧署名'])
        u,end=r['旧题录位置'].split('#L1-L')
        assert u==x['阅读地址']
        w=t[k]=read(book,wr,unquote(u.split('/'+wr+'/')[1])).splitlines()
        assert digest('\n'.join(w).encode())==x['原底稿SHA256']==r['旧页SHA256']
        assert digest(raw(w[:int(end)]))==r['旧题录段SHA256']
        title='\n'.join(w[:int(end)])
        assert r['旧署名']in title and '未完结'in w[int(end)-1]
        urls=re.findall(r'https?://[^\s\]]+',title)
        assert urls==r['题录所列来源'].split()
        links+=len(urls)
        for a in r['北朝帖号及原行和镜像行'].split():
            p,i,j=map(int,a.split('/'));s=n(p)[i-1]
            assert r['作品'] in s and clean(s)==clean(m(p)[j-1])
            if p in (652460,707639):
                assert ('气持样' if k=='2561'else r['旧署名'])in s
            pairs+=1
    assert (links,pairs)==(26,27)
    assert '气持样'in n(652460)[1357] and '黄太吉新政'in n(652460)[1357] and '辽东'in n(652460)[1357]
    assert '2016-05-24'in t['2561'][18] and '2016/5/24'in n(652460)[1357]
    assert '开写'in t['2692'][41]and 'h754321'in t['2692'][41]and '梦回汉唐我为尊'in t['2692'][119]
    assert '第二百七十八节 临高来的首长'in t['2711'][10] and '3410636212'in t['2711'][10]
    assert '第二百七十九节 特别行动的前奏'in cat['2711']['作品']
    assert [x['卷号'] for x in hist if '东欧的战事'in x['作品']]==['2711']
    assert 'thread-728-'in read(pub,pr,'content/2711/README.md')
    for dest,rev,folder in [(north,nr,'content/beichao'),(mirror,sr,'content/9025')]:
        tree=git(dest,'ls-tree','-r','--name-only',rev,'--',folder).decode().splitlines()
        assert tree and not any(re.fullmatch('0*(13506|24899|43319)',Path(f).stem)for f in tree)
    for k,images in [('2238',[49,75,82,218]),('2547',[66]),('2571',[87,130,147,160,173,191,209,211,220])]:
        assert [i for i,x in enumerate(t[k],1)if i>30 and 'Image:'in x]==images
    assert '授权'in t['2155'][86]and '物料编码'in t['2155'][86]
    assert '请大家补充'in t['2888'][83]
    assert '节选自'in t['2589'][16] and '下回分解'in t['2589'][98]
    assert '原来发在贴吧'in n(694225)[11] and '略修改' in n(694225)[11]
    assert all(n(694225)[i-1].startswith('想知aya 于 ')for i in (10,40,64,212,330,358,458))
    assert '兰度'in n(694225)[365]and '同人内容'in n(694225)[365]
    assert all(clean(n(694225)[i-1])==clean(m(694225)[j-1])for i,j in [(12,12),(342,336),(354,346),(366,356),(470,444)])
    for a,b,c,d,z,size in [(40,64,14,36,11,1860),(70,90,42,60,9,1900),(97,242,66,208,71,2867),(250,293,214,256,21,2059)]:
        wiki=[x for x in t['2120'][a-1:b]if x.strip()and not x.startswith('<')]
        post=[x for x in n(694225)[c-1:d]if x.strip()]
        copy=[x for x in m(694225)[c-1:d]if x.strip()]
        assert wiki[1:]==post[1:]and len(post)==z+1
        assert list(map(clean,wiki))==list(map(clean,post))==list(map(clean,copy))
        assert len(clean(''.join(wiki)))==size
    assert len(clean(t['2366'][134]))==245 and clean(t['2366'][134])in clean(n(746113)[23])
    for i,j in [(600178,38),(600206,184)]:
        assert SequenceMatcher(None,clean(t['2709'][35]),clean(n(i)[j-1]),autojunk=False).find_longest_match().size==85
    assert 'Hrdley'in read(book,wr,'data/wikitext/转帖自SC的恶搞.txt').splitlines()[15]
    assert '东莞义士'in n(697671)[9] and '160208672'in n(697671)[13]
    assert digest(raw(n(697671)[17:32]))==next(x['选本SHA256']for x in record('scope-100.csv')if x['编号']=='S0856')
    print('21份历史页、26条原址、27组题录定位、四节112段同文及分署说明复核通过。')
    if '--byline' in sys.argv:
        r=record('rights-names-100.csv')
        assert len(r)==80 and list(inspect(north,[x['署名']for x in r]))==[list(x.values())for x in r]
        print('80个检索署名定位摘要相符。')
if __name__=='__main__':
    args=[Path(p)for p in sys.argv[1:]if p!='--byline']
    if len(args)not in (4,5) or not __debug__:raise SystemExit('python3 check-rights-100.py 原书库 北朝库 同源北朝镜像 补遗库 [授权存档] [--byline]')
    run(*args)
