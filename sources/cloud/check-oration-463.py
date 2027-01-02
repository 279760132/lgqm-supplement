"""第463批复核。参数 私存库或 - 补遗库 [候选书目录] [--wiki 原库] [--archive 17982存页] [--all]。"""
import json,runpy,collections,argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('须启用断言')
BASE='bcb7375e3059ab87c666b5166ccf1009082fe3f4'
K='N0005-01';AUTHOR='赓少';TITLE='一个黑尔主义份子的梦想'
H='1136dc4ae6edec6b8ddb9468a1a81d45060199a40f61e3b753398e34c90febda'
F='99fefdc88e44f37da2c2a5b24dd1da2b402c613771454ccbd5b58c2d1df0652a'
A='7db055a3b6042d2804ad5bd7ebdff081c086fa956d519daeda66125ea04d37bf'
LR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
BOOK='内参-《'+TITLE+'》附相关新闻'
NAME=TITLE+'（讲演）'
ROOT=Path(__file__).resolve().parent
def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def select(p,k):
    return [r for r in read(p) if r['编号']==k]

def length(b):
    return len(''.join(b.decode().split()))

def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())

def full_project(v,b):
    root=v/'library/临高启明同人底稿总集'
    rows=read(root/'底稿索引.csv')
    t=norm(b.decode())
    # 15字内必有一段按原库8字步长对齐的完整8字，命中后再查连续15字。
    short={t[i:i+8]for i in range(len(t)-7)}
    long={t[i:i+15]for i in range(len(t)-14)}
    counts={};same=[]
    for r in rows:
        if not r['文件']:continue
        raw=(root/r['文件']).read_bytes()
        assert sha(raw)==r['SHA256']
        y=norm(raw.decode('utf-8-sig'))
        k=r['卷号']
        counts[k]=counts.get(k,0)+1
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in long for i in range(len(y)-14)):
                same.append((k,r['原序'],sha(raw),*longest(t,y)))
    assert not same,same
    assert len(rows)==3555 and sum(counts.values())==3523
    assert [counts[x] for x in ['1010','2025','2565','2753','2844']]==[495,141,1,1,1]

def longest(s,y):
    # 二分寻找最长连续匹配，返回归一字符偏移，不输出正文。
    def match(m):
        if not m:return 0,0
        pos={}
        for i in range(len(s)-m+1):pos.setdefault(s[i:i+m],i)
        for j in range(len(y)-m+1):
            at=pos.get(y[j:j+m])
            if at is not None:return at,j
        return None
    top=min(len(s),len(y),16)
    if top==0:return 0,0,0
    lo=0
    while match(top):
        lo=top;top*=2
    while lo+1<top:
        mid=(lo+top)//2
        if match(mid):lo=mid
        else:top=mid
    a,b=match(lo)
    return a,b,lo

def corpus(v,p,b):
    import runpy
    c=p/'sources/cloud'
    lib=runpy.run_path(str(c/'check-corpus-389.py'))
    def table(name):
        buf=subprocess.check_output(['git','-C',p,'show',BASE+':sources/cloud/'+name+'.csv'])
        return list(csv.DictReader(io.StringIO(buf.decode('utf-8-sig'))))
    ref=[(r['编号'],r['存本SHA256'])for r in table('catalog')if r['存本SHA256']]
    chapters=[r for r in table('chapters')if r['编号']=='S0631']
    assert len(ref)==1629 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1632 and hits==[(K,0,0,2213)],hits


def get(p,tag,path):return subprocess.check_output(['git','-C',str(p),'show',tag+':'+path])
def parse(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def build(v,p,stage=None,full=False,wiki=None,archive=None):
    c=p/'sources/cloud'
    def old(name):return get(p,BASE,'sources/cloud/'+name)
    def table(name):return parse(old(name+'.csv'))
    jobs={x['编号']:x for x in parse(get(p,BASE,'production/list.csv'))}
    cat={x['编号']:x for x in table('catalog')}
    current=cat[K]
    assert current['分类']=='B' and current['存本SHA256']==F and current['署名']==AUTHOR and current['作品']==NAME
    assert jobs[K]['可开始制作']=='待核' and all(jobs[K][k]=='未见'for k in ['已生成音频','已制成视频','已上传B站'])
    assert jobs['N0005']['已生成音频']=='是' and '仅卷后'in jobs['N0005']['底稿范围']
    assert cat['S0607']['分类']=='E' and not cat['S0607']['存本SHA256'] and '4224'in cat['S0607']['来源']
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        assert (stage/'分章/001.txt').read_bytes()==b
        a=(stage/'附录/001.txt').read_bytes()
        toc,=read(stage/'目录.csv')
        ann,=read(stage/'附录目录.csv')
    else:
        folder=c/'text'/K
        b=(folder/'manuscript.txt').read_bytes()
        assert (folder/'chapters/001.txt').read_bytes()==b
        a=(folder/'annex/001.txt').read_bytes()
        toc,=select(c/'chapters-463.csv',K)
        ann,=select(c/'annex-463.csv',K)
        for n in ('ready','catalog'):
            r,=select(c/(n+'.csv'),K)
            assert r['存本SHA256']==H and r['分类']=='A' and r['署名']==AUTHOR
        ed,=select(c/'editions-463.csv',K)
        assert (ed['基线SHA256'],ed['整理SHA256'],ed['归一SHA256'])==(F,H,sha(norm(b.decode())))
    assert list(toc.values())==[K,'1',TITLE,'1','65','2436',H,current['来源']]
    assert ann==table('annex-155')[0] and ann['SHA256']==sha(a)==A and length(a)==297
    assert sha(b)==H and length(b)==2436 and len(b)==7348
    text=norm(b.decode())
    assert len(text)==2213 and sha(text)==table('editions-155')[0]['归一SHA256']
    aux=a.decode().splitlines()
    assert len(aux)==13 and AUTHOR in aux[2] and aux[7].startswith('完结')and aux[8].startswith('2017-11-29')and aux[11]==TITLE and '未经特别声明'in aux[12]
    sel=b.decode().splitlines()
    assert len(sel)==65 and all(not s if i%2 else s for i,s in enumerate(sel))
    body=dict(enumerate(sel[::2],466))
    assert len(set(body.values()))==32 and body[484]==body[486] and body[484]!=body[485]
    assert all(s.count('“')==s.count('”')and not re.search(r'[*＊□�█]|[xX]{2}|占位|未完|待续|下图|附图|见图|未授权|禁止转载|禁止改编',s)for s in body.values())
    assert all(s.endswith(('。','！','”'))for s in body.values())
    assert body[487].endswith('获得自由。')and body[489].startswith('如果澳宋')and '这一点'in body[489]
    assert all('响彻'in body[i] for i in range(489,498))
    speech=body.copy()
    cut=[['编号','修订17982行','原库行','选本行','原主语起位','唱字位置','宾语起位','歌字位置','句末列','原字','今字','原行SHA256','今行SHA256','引唱所在行','引唱起列','引唱末列','引唱位置SHA256','回退稿SHA256']]
    omitted=table('dream-reserved-155')
    for n,sub,act,obj,pos,stop,m,first,last in [(488,7,23,24,26,27,489,1,56),(498,54,88,89,97,98,498,99,129)]:
        row,=[r for r in omitted if int(r['修订17982行'])==m]
        assert [row['编号'],row['原库行'],row['起列'],row['末列']]==[K,str(38+2*(m-466)),str(first),str(last)]
        z=body[n]
        assert z.startswith('元老院的所有孩子',sub-1)and z[act-1]=='唱'and z[pos-1]=='歌'and z[obj-1]in '这那'
        assert len(z)==stop and z[-1]=='。'
        speech[n]=z[:-1]+'：'
        cut.append([K,n,38+2*(n-466),1+2*(n-466),sub,act,obj,pos,stop,'：','。',sha(speech[n]),sha(z),m,first,last,row['净串SHA256'],F])
    prev=('\n\n'.join(speech.values())+'\n').encode()
    stored=('\n'.join(speech.values())+'\n').encode()
    assert sha(prev)==F and sha(stored)==table('editions-155')[0]['基线SHA256']and norm(prev.decode())==text
    assert len(norm(''.join(body[i]for i in range(466,489))))==1965
    pairs=table('dream-pairs-155')
    assert len(pairs)==42 and all(x['编号']=='N0005' for x in pairs[33:])
    marks=['集会开篇','共同纲领','十五年后','期票与权利','未兑付','提出诉求','平等与时机','1645年','公民权','劝止犯罪','规划民参与','田独铁矿','遭遇与坚持','地方列举','澳宋梦','文内真理部注','石碌与田独','子女','复沓一','安游','复沓二','自由愿景','首处起唱动作','续述与黎母山','五指山','台湾','鸿基','济州岛','南京','广州','直隶','山岗','各群体携手与末次起唱动作']
    lines=[['编号','段序','修订17982行','原库行','朗读行','保留净段列','字符','原净段SHA256','155保留段SHA256','本次SHA256','定位']]
    for j,(r,n)in enumerate(zip(pairs,speech),1):
        x=speech[n]
        assert [r[k] for k in ['编号','顺序','修订17982行','原库行','整理正文行','保留非空白字符','保留段SHA256']]==[K,str(j),str(n),str(36+2*j),str(2*j-1),str(length(x.encode())),sha(x)]
        assert r['保留净段列']=={489:'58–97',498:'1–98'}.get(n,'全段')
        assert (r['源净段SHA256']==sha(x))==(n not in (489,498))
        lines.append([K,j,n,36+2*j,2*j-1,r['保留净段列'],length(x.encode()),r['源净段SHA256'],sha(x),sha(body[n]),marks[j-1]])
    news=old('text/N0005/manuscript.txt')
    assert sha(news)==cat['N0005']['存本SHA256']and len(norm(news.decode()))==712
    examples=[['编号','选本行','选本SHA256','定位行SHA256','可比较之处','区别']]
    for k,i,word,what,why in [('S0100',627,'唱起了国歌。','起唱动作后句号','另有散场，非章末'),('2278-04',156,'唱起歌来。','篇末起唱句收束','是叙事动作，非讲演'),('2105',25,'这首歌','保留指称用语','另有问答'),('S0259',1197,'改编','保留演讲改编提示','作者有明示，本篇为编辑判断')]:
        d=old('text/'+k+'/manuscript.txt')
        x=d.decode().splitlines()[i-1]
        assert sha(d)==cat[k]['存本SHA256']and word in x and jobs[k]['可开始制作']=='是'
        examples.append([k,i,sha(d),sha(x),what,why])
    audit=[['编号','对照','选本归一偏移','对照归一偏移','连续字数'],[K,'W'+BOOK,0,259,1965],[K,'W'+BOOK,1965,2273,248],[K,K,0,0,2213]]
    if wiki:
        raw=get(wiki,LR,'data/wikitext/'+BOOK+'.txt')
        assert sha(raw)=='30393fd7da40202d0a52a5d0100ccec3e2da59e13a55b3e4423674e99f57c97c'
        wk=['']+raw.decode().splitlines()
        assert AUTHOR in wk[16] and '31509393'in wk[17]and '完结'in wk[26]and '附 临高时报新闻一则'in wk[106]
        for r in pairs[:33]:
            n=int(r['修订17982行'])
            x=wk[int(r['原库行'])].strip()
            assert sha(x)==r['源净段SHA256']
            assert (x[57:]if n==489 else x[:98]if n==498 else x)==speech[n]
        for r in omitted:
            assert sha(wk[int(r['原库行'])].strip()[int(r['起列'])-1:int(r['末列'])])==r['净串SHA256']
        assert len(norm(''.join(wk[:38])))==259
        assert len(norm(''.join(wk[:84])+wk[84][:57]))==2273
        assert norm(''.join(wk[int(x['原库行'])] for x in pairs[33:]))==norm(news.decode())
    if archive:
        assert sha(archive.read_bytes())=='5230ebe4b7e76a86df85870c9175e9ee246e2ce2f833be427c732fa27eddbf7d'
        raw=['']+archive.read_text().splitlines()
        clean=lambda x:html.unescape(re.sub('<[^>]*>','',x)).strip()
        assert '31509393'in raw[448]and AUTHOR in clean(raw[444]) and clean(raw[449]).startswith('完结')
        assert '附 临高时报新闻一则'in clean(raw[503])
        assert not any(re.search('授权|许可|著作权|禁止传播|改编|改写|转载|有声',clean(z)) for z in raw[453:516])
        assert all(sha(clean(raw[int(r['修订17982行'])]))==r['源净段SHA256']for r in pairs)
        assert norm(''.join(clean(raw[int(x['修订17982行'])]) for x in pairs[33:]))==norm(news.decode())
    output={'oration-lines':lines,'oration-punctuation':cut,'oration-precedents':examples,'oration-hits':audit}
    if str(v)!='-':
        orig=v/'cloud/155'/K
        assert (orig/'附录/001.txt').read_bytes()==a and (orig/'00 存本.txt').read_bytes()==stored
        assert (orig/'02 整理正文.txt').read_bytes()==prev==(orig/'分章/001.txt').read_bytes()
        assert read(orig/'原件/引唱定位.csv')==omitted
        source=orig/'原件/17982.csv'
        assert sha(source.read_bytes())=='558f91ff021622ed96c92da73f7ace3a3877192d914738e1e3fb2fcdc83bf7fc'
        records=read(source)
        assert len(records)==46 and [r['去引唱净段']for r in records if not 466<=int(r['原行'])<=498]==aux
        assert {int(r['原行']):r['去引唱净段'] for r in records if 466<=int(r['原行'])<=498}==speech
        if archive:assert all(sha(raw[int(r['原行'])])==r['单行HTML字节SHA256']for r in records)
        receipts=[['项目表','SHA256','讲演题署直接命中','黑尔相关行数','相关卷号及行数']]
        for file in sorted((v/'records/audio').glob('*')):
            if file.suffix not in ('.csv','.json'):continue
            t=file.read_text(encoding='utf-8-sig')
            if file.suffix=='.json':t=json.dumps(json.loads(t),ensure_ascii=False)
            assert not any(k in t for k in (K,AUTHOR,'黑尔主义','黑爾主義','临高时报新闻','31509393','演说者赓少','示威集会','我有一个梦','讲演','gwg5201314',F[:12],H[:12]))
            hits=collections.Counter(r['卷号']for r in read(file)if '黑尔'in str(r))if file.suffix=='.csv' else collections.Counter()
            assert dict(hits)=={'全书总表.csv':{'2004':1},'公开稿件.csv':{'2004':1},'底稿对照.csv':{'2004':86,'2006':1},'逐集视频.csv':{'2004':82,'2006':1}}.get(file.name,{})
            receipts.append([file.name,sha(file.read_bytes()),0,sum(hits.values()),'、'.join(k+'卷'+str(j)+'行'for k,j in sorted(hits.items()))])
        assert len(receipts)==8
        compare=[['编号','对读号','题名','署名','461音频','对读SHA256','本篇归一偏移','对读归一偏移','最长同文','处理']]
        selected=[k for k,r in jobs.items()if re.search('黑尔|临高时报新闻|赓少|讲演|一个梦想|我有一个梦|牛五斤',r['作品'])and k!=K]
        assert len(selected)==18
        idx,=v.glob('library/*总集/底稿索引.csv')
        for k in sorted(selected+['2006']):
            if k in ('2004','2006'):
                pool=[r for r in read(idx) if r['卷号']==k and r['文件'] and (k=='2004'or r['原序']=='53')]
                assert pool
                for r in pool:
                    d=(idx.parent/r['文件']).read_bytes()
                    assert sha(d)==r['SHA256']
                    comparison=longest(text,norm(d.decode('utf-8-sig')))
                    assert comparison[2]<15
                    compare.append([K,k+' / '+r['原序'],r['篇名'],r['作者'],jobs[k]['已生成音频'],sha(d),*comparison,'同名人物或卷名，按分集核文'])
                continue
            r=cat[k];digest=r['存本SHA256']
            if not digest:
                assert r['分类']=='E'
                compare.append([K,k,r['作品'],r['署名'],jobs[k]['已生成音频'],'','','','','仅题录，未认定版本或覆盖'])
                continue
            if r['分类']=='A':d=old('text/'+k+'/manuscript.txt')
            else:
                path,=[f for f in (v/'cloud').glob('*/'+k+'/02 整理正文.txt') if sha(f.read_bytes())==digest]
                d=path.read_bytes()
            assert sha(d)==digest
            comparison=longest(text,norm(d.decode('utf-8-sig')))
            assert comparison[2]<15
            comment={'N0005':'已制仅卷后新闻，不重收','N0076':'拟仿另一讲演','S0831':'另署黑尔主义革命史'}.get(k,'同人名或题材，逐稿比对')
            compare.append([K,k,r['作品'],r['署名'],jobs[k]['已生成音频'],digest,*comparison,comment])
        output.update({'oration-receipts':receipts,'oration-compare':compare})
        if full:
            full_project(v,b)
            corpus(v,p,b)
            print('历史总集3523件，461基线1632件，仅同号旧稿命中')
    elif full:raise ValueError('--all 需私存根目录')
    return output
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?')
    q.add_argument('--all',action='store_true');q.add_argument('--wiki',type=Path);q.add_argument('--archive',type=Path)
    arg=q.parse_args()
    for label,tbl in build(arg.private,arg.public,arg.candidate,arg.all,arg.wiki,arg.archive).items():
        with (ROOT/(label+'-463.csv')).open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        assert expected==[list(map(str,r))for r in tbl],label
        print(label,len(tbl)-1)
