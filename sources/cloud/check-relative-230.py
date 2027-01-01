"""复核2216、早篇2042、后发2243的回链、历史底本和同署分集。"""
import argparse,csv,gzip,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('复核需启用断言')
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('public',type=Path)
for opt in 'original private north threads old-index cloud-index'.split():ap.add_argument('--'+opt,type=Path)
ap.add_argument('--before',action='store_true',help='上架前，需传原书库或原件库')
q=ap.parse_args();c=q.public/'sources/cloud'
base='ad2aca830102345abdbb1ebbcb5e535b1ae1e366'
rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def git(repo,r,f):return subprocess.check_output(['git','-C',repo,'show',r+':'+f])
def h(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def rows(name):return [r for r in read((c/name).read_bytes())if r['编号']=='2216']
def table(name,dig):
    data=Path(__file__).with_name(name+'-230.csv').read_bytes()
    assert h(data)==dig
    return read(data)
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(t)).casefold())
def long(y):return SequenceMatcher(None,s,norm(y),autojunk=False).find_longest_match().size
def text(k):return (c/'text'/k/'manuscript.txt').read_bytes()
def obj(b,digest):
    assert h(b)==digest
    return ['']+b.decode().splitlines()
def build(paras):return ('\n\n'.join(paras)+'\n').encode()
parts=table('relative','dea5ac7b48837fe1fa279ae40b6d9192f1a7bdbb09ac52c30ce4b3d093810704')
eps=table('relative-episodes','6ed1a11290075cd28fd13e7219c5982837138fafc705bfae37d885e7084913a8')
jobs={r['编号']:r for r in read(git(q.public,base,'production/list.csv'))}
witness={r['版本']:r for r in rows('witnesses-040.csv')}
part,=rows('chapters-040.csv')
di=part['SHA256'];assert di=='e7fa9a6b1b732dab6b3ca3b8ec7f144816458b35a2c304fdabfc1fa70b69266c'
assert jobs['2216']['可开始制作']=='否'and jobs['2216']['版本指纹']==di[:12]
assert all(jobs['2216'][k]=='未见'for k in ('已生成音频','已制成视频','已上传B站'))
assert jobs['2042']['制作范围']=='音频 1/1 集'and jobs['2621']['制作范围']=='全书 34P'
assert {r['原址']for r in read((c/'answer-links-119.csv').read_bytes())if r['归属'] in ('2042','2216')}=={'https://zhuanlan.zhihu.com/p/32086228','https://zhuanlan.zhihu.com/p/33771864'}
sources=[]
if not q.before:
    sources.extend([text('2216'),(c/'text/2216/chapters/001.txt').read_bytes()])
    assert rows('catalog.csv')[0]['分类']=='A'and len(rows('ready.csv'))==1
    assert rows('text/index.csv')[0]['选本SHA256']==di
    job,=[r for r in read((q.public/'production/list.csv').read_bytes())if r['编号']=='2216']
    assert job['可开始制作']=='是'and di.startswith(job['版本指纹'])and len(job['版本指纹'])>=12
else:assert q.original or q.private
if q.private:
    d=q.private/'cloud/040/2216'
    sources.extend((d/f).read_bytes()for f in ('00 存本.txt','02 整理正文.txt','分章/001.txt'))
if q.original or q.private:
    a=obj(git(q.original,rev,'data/wikitext/刺杀文德嗣.txt')if q.original else(d/'对照/旧页.txt').read_bytes(),witness['旧页']['SHA256'])
    assert '赵学浩'in a[16] and '33771864'in a[17] and '2018-02-12'in a[19] and '未完结'in a[26]
    assert '配图来自'in a[40] and '另一个时空'in a[150] and '32086228'in a[131]
    idx=[i for i in range(46,124)if a[i].strip()]
    assert idx==[int(r['旧页行'])for r in parts]
    sources.append(build(a[i]for i in idx))
    annex=[build([a[40]]),build([a[139].strip("'")]+[a[i]for i in (141,143,145,147,150,152)]),build([a[131]])]
    assert [h(z)for z in annex]==[r['SHA256']for r in rows('annex-040.csv')]
    if q.private:
        assert annex==[(d/'附录'/f'{j:03}.txt').read_bytes()for j in (1,2,3)]
        assert h((d/'对照/旧页.txt').read_bytes())==witness['旧页']['SHA256']
assert all(h(x)==di for x in sources)
b=sources[0];s=norm(b.decode());lines=['']+b.decode().splitlines()
assert len(lines)==68 and len(parts)==34 and len(''.join(b.decode().split()))==3500
assert len(s)==3112 and h(s)=='3404f192aff9820e45386977a3d9ebbb7467d80090c503e043b6a2d965663d8f'
assert '1666年'in lines[1] and 'glock17'in lines[15]and lines[17].startswith('glock17')and '17时'in lines[19]
assert '一命呜呼'in lines[63]and '逮捕'in lines[65]and '5 月 20'in lines[67]
assert not re.search(r'[歌唱曲*□�]|[xX]{2,}',b.decode())
for j,r in enumerate(parts,1):
    i=2*j-1;v=lines[i]
    assert r['选本行']==str(i)and r['历史总集与续校行']==str(i+2)
    assert h(v)==r['段SHA256']and len(''.join(v.split()))==int(r['非空白字符'])
    assert r['旧页']==part['来源']+'#L'+r['旧页行']
    assert v.count('“')==v.count('”')and v.count('（')==v.count('）')
if q.original:
    x=obj(git(q.original,rev,'data/wikitext/《初晴传》大结局：南海之死.txt'),'47eb8d4968087753b10d1bd7c7419dc85f1cfa8d8bdb03153f7830584353999d')
    r=obj(git(q.original,rev,'data/wikitext/反髡军.txt'),'3a383005e51de5c0b540eeda391f9cfb35c72fa9c17e169c7cc09501cd0347b4')
    assert '赵学浩'in x[16]and a[131].split('：')[1]in x[17]and '2017-12-16'in x[19] and '初晴传'in x[17]
    assert [a[i]for i in [143,145,147,150]]==[x[i]for i in [137,139,141,146]]
    assert '2018-07-05'in r[19]and '赵学浩'in r[7]and '刺杀文德嗣'in r[117]
    assert norm(r[117])==norm(text('2243').decode().splitlines()[64])
if q.north:
    n=obj(git(q.north,nr,'content/beichao/731190.md'),'38c0c0162771639fbfecc1288124f0291671a6d3990147069b535621356742ed')
    y=obj(git(q.north,nr,'content/beichao/761241.md'),'37684e1946e5087a6c35bf82ae3d8e6eed5e79c5d8f017a9113345c5eb618851')
    assert '赵学浩'in n[96]and '赵学浩'in y[86]and '刺杀文德嗣'in y[88]
    if q.original or q.private:assert [n[i]for i in [102,104,106,108]]==[a[i]for i in [143,145,147,150]]
    if q.original:assert y[88]==r[117]
if q.threads:
    expected={(761241,11942326):'213271f32b5abb55632eb7e4f390fbfd48bd4bacc16511aa564e2c9d670e9ffa',
              (731190,10966145):'cc53c0578c552c22e4e2586135e38ee1f482915f31d9c9bee7b4c61093f7f997'}
    seen={}
    with gzip.open(q.threads,'rb')as st:
        for line in st:
            if not(b'11942326'in line or b'10966145'in line):continue
            doc=json.loads(line)
            for post in doc['posts']:
                key=(int(doc['tid']),int(post['pid']))
                if key in expected:
                    seen[key]=h(post['content'])
                    if q.north:
                        pars=[s0.strip()for s0 in re.sub('<[^>]*>','',post['content']).splitlines()if s0.strip()]
                        assert pars==([y[88]]if key[0]==761241 else n[98:109:2])
    assert seen==expected
for key,n0 in {'2042':6,'2243':5,'2303':2,'2924':4,'2157':4,'N0038':3,'F03':3,'S0806':5,'N0001':7,'S0783':8,'2567':5,'S0722':5,'S0879':2}.items():
    z=text(key);assert h(z).startswith(jobs[key]['版本指纹'])and long(z.decode())==n0
for key,seq,expected0 in [('S0806',[1,2,3,4,5,6,7,9],[3,3,3,2,3,3,2,3]),('N0001',[1],[3]),('2924',[1,2],[4,4])]:
    assert [long((c/'text'/key/'chapters'/f'{i:03}.txt').read_text())for i in seq]==expected0
assert len(eps)==34 and max(int(r0['最长归一同文'])for r0 in eps)==7
if q.private:
    lib=q.private/'library/临高启明同人底稿总集'
    ref,=[r0 for r0 in read((lib/'底稿索引.csv').read_bytes())if r0['卷号']=='2216'and r0['原序']=='1']
    L=obj((lib/ref['文件']).read_bytes(),'364f8b41e82792d82b0604c86c44aa33b4c282d36779698b03aae3feee759648')
    E=obj((d/'对照/旧选含说明.txt').read_bytes(),witness['旧选含说明']['SHA256'])
    assert len(L)==len(E)==86 and L[3:70]==lines[1:] and L[71]==a[131]
    assert [i for i in range(1,len(L))if L[i]!=E[i]]==[71]
    rec=q.private/'records/audio';rr={}
    for name in '全书总表 八部制作清单 八部备份核验 公开稿件 底稿对照 逐集视频 投稿记录'.split():
        p=rec/(name+('.json'if name=='投稿记录'else'.csv'));v=p.read_text(encoding='utf-8-sig')
        assert not any(word in v for word in '刺杀文德嗣 刺杀 命运的枪声 33771864 32086228 第五共和国 席亚洲 八角大楼 南海之死'.split())
        if '赵学浩'in v:assert name=='八部制作清单'
        if p.suffix=='.csv':rr[name]=read(p.read_bytes())
    tape=[r0 for r0 in rr['八部制作清单']if '赵学浩'in r0['作者']]
    backup=[r0 for r0 in rr['八部备份核验']if r0['书名']=='琉球之风']
    assert len(tape)==len(backup)==34
    p=q.private/'library/临高启明同人底稿续校/主线可开工/2621 琉球之风'
    archive={key:(p/fname).read_bytes()for key,fname in [('卷首','01 卷首.txt'),('正文','02 正文.txt'),('附录','03 附录.txt')]}
    ranges=[]
    for i,(ep,source,copy)in enumerate(zip(eps,tape,backup),1):
        assert ep['分集名']==source['分集名']==copy['分集名']
        assert ep['分集']==source['分集']==copy['集号']==str(i)
        data=archive[ep['依据']]
        assert source['卷号']=='2621'and ep['依据文件SHA256']==source['底稿SHA256']==h(data)
        words=data.decode().splitlines();lo=int(ep['起行'])-1;hi=int(ep['止行'])
        if 1<i<34:
            assert words[lo]==source['原题']and words.count(source['原题'])==1
            ranges.extend(range(lo,hi))
        else:assert [lo,hi]==[0,len(words)]
        unit='\n'.join(words[lo:hi]).strip()
        assert len(norm(unit))==int(ep['归一字数'])and h(norm(unit))==ep['对照段归一SHA256']
        assert long(unit)==int(ep['最长归一同文'])
    assert ranges==list(range(len(archive['正文'].decode().splitlines())))
if q.old_index or q.cloud_index:
    anchors={s[i:i+8]for i in range(len(s)-7)}
    def compare(f,dig,nrows,expected):
        assert h(f.read_bytes())==dig;found={}
        with f.open(encoding='utf-8')as st:
            for num,line in enumerate(st,1):
                key,v=line.rstrip('\n').split('\t',1)
                if any(v[j:j+8]in anchors for j in range(0,len(v)-7,8)):
                    m=SequenceMatcher(None,s,v,autojunk=False).find_longest_match()
                    if m.size>=15:found[key]=tuple(m)
        assert num==nrows and expected==found
    if q.old_index:compare(q.old_index,'3655199685c82c488bfff614e5124b374a13a349ad0ccdc2eb54155ad568726a',15582,{'L2216/2773':(0,48,3112),'W刺杀文德嗣':(0,336,3112)})
    if q.cloud_index:compare(q.cloud_index,'8bf76d9618ec94f0d6e68a46e0f85800f3f6b75f0c927e2b404d0147aab29dce',1513,{'2216':(0,0,3112)})
print('2216，34段3500字。已核',','.join(k for k,v in vars(q).items()if v))
