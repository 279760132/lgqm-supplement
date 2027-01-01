"""只读离线复验第097批署名追溯与十八项历史来源，见 rights-097.md。"""
import tarfile,unicodedata,sys,re,csv,hashlib,io,subprocess
from pathlib import Path
from urllib.parse import unquote
here=Path(__file__).resolve().parent
pr='9d0d8e64077bc1f99d616ff22f372ea363d90256'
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
    key=re.compile(r'转载|转贴|转帖|转发|转去|转走|转吧|轉載|轉貼|轉帖|轉發|可转|随意.{0,3}转|欢迎.{0,3}转|版[权權]|著作[权權]|作者同意|征得同意|[授受][权權]|许可协议|知识共享|无偿|公有领域|放弃.{0,4}权|创作共用|无需.{0,6}同意|不必.{0,6}同意|署名.{0,6}可|注明.{0,6}可|注明.{0,3}(作者|原帖|出处)|自由.{0,3}(使用|传播|转发|发布|转贴|取用)|原文链接|保留.{0,4}署名|标明.{0,3}(原作|原帖|作者|出处)|仅供转载|禁止.{0,4}(复制|传播|分享)|外站.{0,3}发|不许搬|可搬|搬运|收录|收入.{0,4}合集|可自由|可随意|随便转|转到|转至|轉至|收入[百維维]|任意转|转载请|发到别|传到别|搬到|搬去|存档请|授权给|复制传播|让渡|开放授权|无须许可|非商业|非商用|公共领域|开源协议|引述请|引用请|允许.{0,4}(传播|使用|公开|刊登|放出)|随便.{0,3}(用|发|拿)|爱转|自取|社交平台|免费.{0,5}(授权|转|使用)|商业使用|用于商业|授权范围|本站|搬出|以外.{0,3}(网站|论坛)|个人.{0,3}网站|转载权|copyleft|creative commons|\bcc0\b|cc[ -]?by')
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
    ready=idx(data('ready'));full=idx(data('text/index'));scope=idx(record('scope-097.csv'))
    allbooks=idx(data('catalog'));prod=idx(table(read(pub,pr,'production/list.csv')))
    assert ready.keys()=={k for k,v in prod.items()if v['可开始制作']=='是'}=={k for k,v in allbooks.items()if v['分类']=='A'}
    assert len(ready)==800 and len(full)==760 and len(scope)==40 and ready.keys()-full.keys()==scope.keys()
    assert sum(int(y['非空白字符'])for y in scope.values())==203458 and sum(int(y['正文分件'])for y in scope.values())==113
    for k,y in ready.items():
        assert y==allbooks[k]and y['选用范围']==prod[k]['底稿范围']
        assert y['存本SHA256'].startswith(prod[k]['版本指纹'])and prod[k]['版本指纹']
        if k in full:
            assert y['存本SHA256']==full[k]['选本SHA256']
            continue
        x=scope[k];b=x['核稿批次'];a=idx(data('release-additions-'+b))[k]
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
    print('096末800个开工编号、40项书目及113件目录相符。'+('实存复验通过。' if private else''))
def run(book,north,mirror,pub,private=None):
    check_ready(pub,private)
    catalog={(x['卷号'],x['原序或制作序号']):x for x in table(read(pub,pr,'catalog.csv'))}
    items=record('rights-097.csv')
    assert len({r['编号'] for r in items})==18 and len(items)==19
    def n(i):return read(north,nr,f'content/beichao/{i}.md').splitlines()
    main=n(652460)
    side=read(mirror,sr,'content/9025/652460.md').splitlines()
    forum=n(613300)
    t={};linepairs=links=orig=0
    for r in items:
        k=r['编号'];x=catalog[k,r['原序']]
        assert x['篇名']==r['篇名']
        assert (x['作品'],x['作者'])==(r['作品'],r['署名'])
        u,end=r['旧题录位置'].split('#L1-L')
        assert u==x['阅读地址']
        w=t[k if k!='2778'else k+'-'+r['原序']]=read(book,wr,unquote(u.split('/'+wr+'/')[1])).splitlines()
        assert digest('\n'.join(w).encode())==x['原底稿SHA256']==r['旧页SHA256']
        assert digest(raw(w[:int(end)]))==r['旧题录段SHA256']
        title='\n'.join(w[:int(end)])
        assert r['署名'] in title and '未完结' in w[int(end)-1]
        src=re.findall(r'https?://[^\s\]]+',title)
        assert src==r['题录所列来源'].split()
        orig+=len(src)
        if r['北朝652460行']:
            first=main[int(r['北朝652460行'])-1]
            second=side[int(r['同源镜像行'])-1]
            assert clean(first)==clean(second)
            assert r['作品'] in first and r['署名'] in first
            linepairs+=1
        for line in r['北朝613300行'].split():
            a=forum[int(line)-1]
            i=re.search(r'/p/(\d+)',src[0])[1]
            assert i in a and r['作品'] in a
            if line in ('2054','1678','1562','1782','1844','1572','1956'):assert r['署名'] in a
            links+=1
    assert (orig,linepairs,links)==(20,12,15)
    assert '不当内容声明'in t['2615'][1]
    assert '黄凡丁'in t['2704'][10]and '黄凡丁'in t['2704'][37] and '作家黄凡丁'in t['2704'][50]
    assert '道长飞天记'in t['2793'][36] and '道火燎原'in t['2793'][36]
    assert '美式足球'in t['2801'][35] and '待'in t['2801'][53]and '换个主题'in t['2396'][82]
    assert '66213367047'in t['2271'][9]
    assert '2017-12-17'in t['2778-1'][18] and '2017-12-20'in t['2778-2'][18]
    assert '启程'in t['2778-1'][16]and '偶遇'in t['2778-2'][16]
    for k,a in [('2871',[38,57]),('2251',[28,68,120,183]),('2354',[35,51,79])]:
        assert [i for i,x in enumerate(t[k],1)if i>26 and x.startswith('==')]==a
    assert '4105734368'in forum[1553]and '4108975072'in forum[1561]
    assert '4105734368' not in ''.join(t['2669'])and '4108975072'in t['2669'][10]
    parts=read(pub,pr,'sources/parts.csv').splitlines()
    assert '4105734368'in parts[1024] and '4108975072'in parts[1025]
    for post,i,j in [(613300,1554,1552),(613300,1562,1560),(707639,342,332),
                     (753128,118,102),(753128,478,462),(753128,152,136)]:
        assert clean(n(post)[i-1])==clean(read(mirror,sr,f'content/9025/{post}.md').splitlines()[j-1])
    assert '广州的新生活运动'in n(712815)[145] and '这个角色'in n(612947)[269]
    assert '原子光谱'in n(562776)[137] and '自取'in n(562776)[141]
    print('18号19页、20条原址、12对辑录、15处贴吧汇集帖记录及作者说明相符。')
    if '--byline' in sys.argv:
        r=record('rights-names-097.csv')
        assert len(r)==68 and list(inspect(north,[x['署名']for x in r]))==[list(x.values())for x in r]
        print('68个检索署名定位摘要相符。')
if __name__=='__main__':
    args=[Path(p)for p in sys.argv[1:]if p!='--byline']
    if len(args)not in (4,5) or not __debug__:raise SystemExit('python3 check-rights-097.py 原书库 北朝库 同源北朝镜像 补遗库 [授权存档] [--byline]')
    run(*args)
