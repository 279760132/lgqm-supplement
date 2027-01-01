"""只读离线复验第094批署名追溯与十四项历史来源，见 rights-094.md。"""
import runpy,sys,re,csv,hashlib,io,subprocess
from pathlib import Path
from urllib.parse import unquote
here=Path(__file__).resolve().parent
pr='74555a441073760d58057fd5222fb75732e5e5bf'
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
    aliases='汉家天子使 战列熊猫 filo2001 isdily pwatx1 diwushuang diwushuang618 真红骑士 老烟吹灯 盗泉子 wzx500623 bushi 平成球圣 itany zhaozhanghua angel8th wangyongsk 土鳖坑替牛 洪璜楠 希奇虫子 海盗 相当坑的 xuelindiao 荣誉的条顿骑士 笑看风云淡 命运选中的人'.split()
    who.update({r['norm'](a):a for a in aliases})
    patt=r'转载|转贴|转帖|转发|轉載|轉發|轉帖|轉貼|轉載權|复制传播|自由使用|自由转|随便转|随意转载|随意转|可转载|转吧|转哦|拿走|授权|授權|许可协议|协议授权|版权|版權|著作权|所有权|传播权|署名权|不保留|知识共享|公共领域|公开领域|共享协议|无须许可|无须授权|允许转|知会|注明原作|注明来源|注明出处|注明作者|转至|随便用|尽管用|任意使用|任意转|随意使用|随意发|自由传播|自便|同意转载|同意授权|使用权|授权书|分发权|出版许可|独家协议|商用|cc[ -]?by|cc0|creative commons|copyleft|公有领域|任何人使用|任何人都可以|随便拿去|随便发|欢迎转|欢迎引用|随便引用|无版权|不主张|署名.{0,6}即可|注明.{0,6}即可|随便改|自由改|搬运|禁止转|不许转载|收录'
    r['examine'].__globals__['term']=re.compile(patt)
    stats={a:[]for a in who.values()}
    for k,n,i,o,c,p,_ in r['examine'](north):stats[k].append((n,i,o,c,p))
    rows=record('rights-names-094.csv')
    assert len(rows)==len(stats)
    for row in rows:
        log=stats[row['检索署名']]
        index=''.join(f'{n}:{i}:{o}:{c}:{p}\n'for n,i,o,c,p in sorted(log)).encode()
        assert list(row.values())[1:]==[str(len({x[0] for x in log})),str(len(log)),*[str(sum(bool(x[i]) for x in log))for i in (2,3,4)],digest(index)]
    print(len(rows),'个检索署名与定位摘要相符')
def check_ready(pub,private):
    def data(name):return table(read(pub,pr,'sources/cloud/'+name+'.csv'))
    def idx(a):
        d={r['编号']:r for r in a}
        assert len(d)==len(a)
        return d
    ready=idx(data('ready'));full=idx(data('text/index'));scope=idx(record('scope-094.csv'))
    allbooks=idx(data('catalog'));prod=idx(table(read(pub,pr,'production/list.csv')))
    assert ready.keys()=={k for k,v in prod.items()if v['可开始制作']=='是'}=={k for k,v in allbooks.items()if v['分类']=='A'}
    assert len(ready)==784 and len(full)==760 and len(scope)==24 and ready.keys()-full.keys()==scope.keys()
    assert sum(int(y['非空白字符'])for y in scope.values())==95708 and sum(int(y['正文分件'])for y in scope.values())==64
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
    print('093末784个开工编号、24项书目及64件目录相符。'+('实存复验通过。' if private else''))
def run(book,north,mirror,pub,private=None):
    check_ready(pub,private)
    picks=record('rights-094.csv')
    assert len(picks)==15 and len({r['编号']for r in picks})==14
    src=table(read(pub,pr,'catalog.csv'))
    w={}
    def n(num):return read(north,nr,'content/beichao/'+str(num)+'.md').splitlines()
    def m(num):return read(mirror,sr,'content/9025/'+str(num).zfill(6)+'.md').splitlines()
    for r in picks:
        k=r['编号'];a,=[x for x in src if x['卷号']==k and x['原序或制作序号']==r['原序']]
        assert a['篇名']==r['题名'] and a['作者']==r['署名']
        u,end=r['题录位置'].split('#L1-L')
        assert u==a['阅读地址']
        t=read(book,wr,unquote(u.split('/'+wr+'/')[1])).splitlines()
        assert digest('\n'.join(t).encode())==r['旧页SHA256']==a['原底稿SHA256']
        assert digest(raw(t[:int(end)]))==r['题录段SHA256']
        w[k,r['原序']]=t
        if r['北朝首发位置']:
            z=re.search(r'/(\d+).md#L4-L10$',r['北朝首发位置'])[1]
            assert 'tid='+z in ''.join(t[:int(end)])
            assert r['同源镜像位置'].endswith('/'+z.zfill(6)+'.md#L4-L5')
            au=r['署名'].split('（')[0]
            assert n(z)[4]==m(z)[4]=='author: '+au
            assert n(z)[9].startswith(au+' 于 ')
    a=n(11757)
    assert a[225].startswith('bushi 于 ') and a[233].count('吹牛')==2 and '版权和所有权'in a[233]
    assert clean(a[233])==clean(m(11757)[215]) and 'WIKI'in a[477]
    a=n(603406)
    assert 'WIKI'in a[163] and a[171].startswith('angel8th 于 ') and a[177]==m(603406)[167]=='同意，加油'
    assert n(634777)[69]==m(634777)[65] and '冯骥才'in n(634777)[69]
    for num,i,j in [(114614,248,226),(114614,294,266),(630409,132,130)]:
        assert clean(n(num)[i-1])==clean(m(num)[j-1])
    z=n(33847)
    assert z[1563].startswith('tr19821201 于 ') and '随意转载'in z[1571]
    x=w['2225','1'];y=w['2225','2'];u=n(101207)
    s=clean(''.join(x[41:150]));t=clean(''.join(y[28:129]))
    assert len(s)==len(t)==4902 and [i for i,(a,b)in enumerate(zip(s,t),1)if a!=b]==[3134]
    assert t==clean(''.join(u[11:32]).split('编辑',1)[1])
    assert s[3133]==x[101][87]=='道' and t[3133]==y[82][87]==u[31][1205]=='到' and x[109][87]=='到'
    a=w['2144','1']
    assert a[228][44]=='*' and '终焉'in a[354] and '4295951446' in n(613300)[1963]
    assert '五百废的末日'in n(652460)[1445] and '登陆十六年后的故事'in n(652460)[1609]
    if private:
        old=next((private/'library').glob('*续校/未完或缺文/2225 */02*txt')).read_text().splitlines()
        assert old[56][87]=='道'and clean(''.join(old[2:]))==s
        folder=private/'cloud/025/2144'
        body=(folder/'02 整理正文.txt').read_bytes()
        parts=[x.read_bytes()for x in sorted((folder/'分章').glob('*.txt'))]
        assert len(parts)==4 and b''.join(parts)==body and digest(body)=='9a4084d309dc829c57b0ee2a60da5304e1d31462ffd52a16aa101aae4c1e4166'
        assert a[228]==body.decode().splitlines()[182]
    print('14号15份旧页、13个北朝原帖及同源署名、2225与2144复核通过。')
if __name__=='__main__':
    many='--byline'in sys.argv
    args=[a for a in sys.argv[1:]if a!='--byline']
    if not __debug__ or len(args)not in(4,5):sys.exit('python3 check-rights-094.py 原书库 北朝库 同源北朝镜像 补遗库 [授权存档] [--byline]')
    run(*map(Path,args))
    if many:scan(Path(args[1]))
