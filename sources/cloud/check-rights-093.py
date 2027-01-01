"""只读离线复验第093批署名追溯与八项历史来源，见 rights-093.md。"""
import runpy,sys,re,csv,hashlib,io,subprocess
from pathlib import Path
from urllib.parse import unquote
here=Path(__file__).resolve().parent
pr='dccb2a5c71e02889ea2a65afcf2d396f09737a25'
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
def scan(north):
    r=runpy.run_path(str(here/'check-rights-087.py'))
    who=r['who']
    aliases='汉家天子使 战列熊猫 filo2001 isdily pwatx1 diwushuang diwushuang618 真红骑士 安娜其 sadnesstear 老烟吹灯 北楼的孤独 一炮击沉 h754321 盗泉子 wzx500623 daqunshan 忧国骑士 伊格德拉修'.split()
    who.update({r['norm'](a):a for a in aliases})
    extra=r'公开发布|公开发表|转录|无须许可|复制传播|可随意|同人授权|授权协议|免费转载|合理使用|搬去|可搬|外站|网络共享|欢迎扩散|分享给|授权书|授予|禁止摘录|别人转|可引用|保留作者|转吧|转就|转都|全平台|随你转|拿走不谢|著作財產權|著作權|版權|授權|轉錄|轉發|用吧|可以用|感谢收录|随意发|可以搬|转发需|公有领域|自由传播|随便拿|署名-非商业|附件协议|创作共用|传播共享|知识共用|反对转载|不许搬'
    r['examine'].__globals__['term']=re.compile(r['term'].pattern+'|'+extra)
    stats={a:[]for a in who.values()}
    for k,n,i,o,c,p,_ in r['examine'](north):stats[k].append((n,i,o,c,p))
    rows=record('rights-names-093.csv')
    assert len(rows)==len(stats)
    for row in rows:
        log=stats[row['检索署名']]
        index=''.join(f'{n}:{i}:{o}:{c}:{p}\n'for n,i,o,c,p in sorted(log)).encode()
        assert list(row.values())[1:]==[str(len({x[0] for x in log})),str(len(log)),*[str(sum(bool(x[i]) for x in log))for i in (2,3,4)],digest(index)]
    print(len(rows),'个检索署名与定位摘要相符')
def run(book,north,mirror,pub):
    def data(name):return table(read(pub,pr,'sources/cloud/'+name+'.csv'))
    def keyed(z):
        d={r['编号']:r for r in z}
        assert len(d)==len(z)
        return d
    ready=keyed(data('ready')); full=keyed(data('text/index')); seen=keyed(data('scope-092'))
    prod=keyed(table(read(pub,pr,'production/list.csv')))
    assert {k for k,r in prod.items() if r['可开始制作']=='是'}==set(ready)
    assert len(ready)==781 and len(full)==760
    extra=keyed(data('release-additions-092'))
    assert set(extra)=={'2275'} and extra['2275']['公开范围']=='仅公开书目'
    seen.update(extra)
    assert set(ready)-set(full)==set(seen)
    for k,v in seen.items():assert v['选本SHA256']==ready[k]['存本SHA256']
    source=record('rights-093.csv')
    hist={r['卷号']:r for r in table(read(pub,pr,'catalog.csv'))}
    assert {r['编号']for r in source}==set('2540 2112 2762 2061 2071 2143 2465 2083'.split())
    for r in source:
        k=r['编号'];a=hist[k]
        assert a['作品']==r['作品']and a['作者']==r['署名']and a['原底稿SHA256']==r['旧页SHA256']
        assert r['固定来源'].split('#')[0]==a['阅读地址']
        x=read(book,wr,unquote(a['阅读地址'].split('/'+wr+'/')[1])).splitlines()
        assert digest('\n'.join(x).encode())==a['原底稿SHA256']
        i,j=map(int,r['固定来源'].split('#L')[1].split('-L'))
        assert digest(raw(x[i-1:j]))==r['题录段SHA256'] and '未完结' in x[j-1]
        for key in r['原帖号'].split('、'):assert key in ''.join(x[i-1:j])
        if k=='2143':
            t=read(north,nr,'content/beichao/19549.md').splitlines()
            assert 'ayooyoo' in t[25] and '借' in t[25] and 'ayooyoo'not in ''.join(x)
            assert all(clean(x[i-1])==clean(t[i-1+d])for a,b,d in [(24,36,-12),(40,70,16)] for i in range(a,b+1,2))
            z=read(north,nr,'content/beichao/5448.md').splitlines()
            m=read(book,wr,'data/wikitext/髡事指录.txt').splitlines()
            assert z[29].startswith('ayooyoo 于 2011-10-4') and z[39]=='咒车秘术'
            assert x[35]==t[23] and t[23][2:]==z[41]==m[937] and len(z[41])==172 and len(clean(z[41]))==146
            which,=[u for u in table(read(pub,pr,'catalog.csv')) if u['卷号']=='2014' and u['篇名']=='咒车秘术']
            assert which['原序或制作序号']=='115' and which['阅读地址'].endswith('#L938-L938')
    assert not git(north,'ls-tree','-r',nr,'content/beichao/12068.md')
    assert not git(mirror,'ls-tree','-r',sr,'content/9025/012068.md','content/9025/12068.md')
    print('092末21项书目与8份旧页、原帖号、两段作者发文核对通过')
if __name__=='__main__':
    if not __debug__ or len(sys.argv)not in (5,6):sys.exit('python3 check-rights-093.py 原书库 北朝库 同源北朝镜像 补遗库 [--byline]')
    run(*map(Path,sys.argv[1:5]))
    if '--byline' in sys.argv:scan(Path(sys.argv[2]))
