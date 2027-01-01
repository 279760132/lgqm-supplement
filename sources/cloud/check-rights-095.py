"""只读离线复验第095批署名追溯与十八项历史来源，见 rights-095.md。"""
import tarfile,unicodedata,sys,re,csv,hashlib,io,subprocess
from pathlib import Path
from urllib.parse import unquote
here=Path(__file__).resolve().parent
pr='2fdab1fc5874e63075a90c3228b204b33847a6c4'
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
    key=re.compile(r'转载|转贴|转帖|转发|转去|转走|转吧|轉載|轉貼|轉帖|轉發|可转|随意.{0,3}转|欢迎.{0,3}转|版[权權]|著作[权權]|作者同意|征得同意|[授受][权權]|许可协议|知识共享|无偿|公有领域|放弃.{0,4}权|创作共用|无需.{0,6}同意|不必.{0,6}同意|署名.{0,6}可|注明.{0,6}可|注明.{0,3}(作者|原帖|出处)|自由.{0,3}(使用|传播|转发|发布|转贴|取用)|原文链接|保留.{0,4}署名|标明.{0,3}(原作|原帖|作者|出处)|仅供转载|禁止.{0,4}(复制|传播|分享)|外站.{0,3}发|不许搬|可搬|搬运|收录|收入.{0,4}合集|copyleft|creative commons|\bcc0\b|cc[ -]?by')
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
    ready=idx(data('ready'));full=idx(data('text/index'));scope=idx(record('scope-095.csv'))
    allbooks=idx(data('catalog'));prod=idx(table(read(pub,pr,'production/list.csv')))
    assert ready.keys()=={k for k,v in prod.items()if v['可开始制作']=='是'}=={k for k,v in allbooks.items()if v['分类']=='A'}
    assert len(ready)==789 and len(full)==760 and len(scope)==29 and ready.keys()-full.keys()==scope.keys()
    assert sum(int(y['非空白字符'])for y in scope.values())==129881 and sum(int(y['正文分件'])for y in scope.values())==81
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
    print('094末789个开工编号、29项书目及81件目录相符。'+('实存复验通过。' if private else''))
def run(book,north,mirror,pub,private=None):
    check_ready(pub,private)
    catalog={x['卷号']:x for x in table(read(pub,pr,'catalog.csv'))}
    items=record('rights-095.csv')
    assert len({r['编号'] for r in items})==len(items)==19
    def n(i):return read(north,nr,f'content/beichao/{i}.md').splitlines()
    def m(i):return read(mirror,sr,f'content/9025/{i}.md').splitlines()
    t={}
    for r in items:
        k=r['编号'];x=catalog[k]
        assert (x['作品'],x['作者'])==(r['作品'],r['署名'])
        u,end=r['旧题录位置'].split('#L1-L')
        assert u==x['阅读地址']
        w=t[k]=read(book,wr,unquote(u.split('/'+wr+'/')[1])).splitlines()
        assert digest('\n'.join(w).encode())==x['原底稿SHA256']==r['旧页SHA256']
        assert digest(raw(w[:int(end)]))==r['旧题录段SHA256']
        assert r['署名'] in '\n'.join(w[:int(end)])
        if r['北朝定位']:
            i=int(r['北朝定位'].split('/')[-1].split('.')[0])
            assert nr in r['北朝定位'] and n(i)[4]=='author: '+r['北朝发帖署名']
    for i,a,b in [(649980,626,424),(649980,630,426),(649980,634,428),(662004,12,12),
                  (539801,2118,1852),(713527,524,488),(713527,540,502)]:
        assert clean(n(i)[a-1]) and clean(n(i)[a-1])==clean(m(i)[b-1])
    assert '成默' in t['2050'][36] and '孙立' in t['2050'][36]
    assert '终章' in t['2192'][23] and '转帖' in t['2192'][29]
    assert '十一' in t['2403'][21] and '（十）' in t['2403'][22]
    assert '欢迎改进修改' in t['2289'][93]
    assert '第一幕' in t['2587'][52] and '改编' not in ''.join(t['2587'])
    assert '第一人称' in t['2588'][42] and '1984' in t['2588'][125]
    assert 'dhunter221' in t['2596'][35] and '已不可找' in t['2596'][13]
    for a,s in [(138,'1281456344'),(76,'3051762550')]:assert s in n(613300)[a-1]
    for a,k in [(2050,'2596'),(1938,'2134'),(1102,'2289')]:
        assert catalog[k]['作品'] in n(652460)[a-1]
    x=n(649980)
    assert x[217].startswith('真红骑士 于')and '气持样' in x[625]and '4602527770'in x[629]and '重新排版'in x[633]
    x=n(539801)
    assert max(i for i,a in enumerate(x,1)if a.startswith('紫樱花灬沫兮 于 '))==2096 and 'WIKI'in x[2117]
    x=n(713527)
    assert 'WIKI'in x[523]and x[539]=='可以' and '煞破狼 于 'in ''.join(x[524:539])
    x=n(709625)
    assert 'WIKI'in x[53]and 'chizhongyao'in x[59]and x[63].startswith('chizhongyao 于 ')and x[65]=='没问题'
    assert x[87].startswith('plhsj 于 ') and '蒙古族' in x[95]
    print('19份历史题录与整页指纹、北朝原帖和同源镜像指定位置相符。')
    if '--byline' in sys.argv:
        r=record('rights-names-095.csv')
        assert len(r)==60 and list(inspect(north,[x['署名']for x in r]))==[list(x.values())for x in r]
        print('60个检索署名定位摘要相符。')
if __name__=='__main__':
    args=[Path(p)for p in sys.argv[1:]if p!='--byline']
    if len(args)not in (4,5) or not __debug__:raise SystemExit('python3 check-rights-095.py 原书库 北朝库 同源北朝镜像 补遗库 [授权存档] [--byline]')
    run(*args)
