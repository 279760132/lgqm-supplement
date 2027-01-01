"""S0054 复核。参数为私存根目录、补遗根目录。合并前加 --draft，另可用 --snap 存页目录。"""
import argparse,csv,hashlib,io,json,re,runpy,subprocess,unicodedata
from pathlib import Path
from lxml import html
if not __debug__:raise SystemExit('请启用断言')
HERE=Path(__file__).resolve().parent
BASE='1696e32ac4cbf4a8302fbeb5616d87aeffe8f649'
K='S0054'
DIGEST='30634d6efe083b736d1520c4725186e4acfffc336d16f0e783b1721f3f8b130c'
TITLE='髡事志异之《澳洲尸妓》'
AUTHOR='刘明传123456'
def h(b):return hashlib.sha256(b.encode()if isinstance(b,str)else b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def parse(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(p):return parse(p.read_bytes())
def one(seq):
 item,=seq
 return item
def historical(p,name):return subprocess.check_output(['git','-C',str(p),'show',BASE+':'+name])
def project(v,p,cat,jobs,body):
    root=v/'records/audio'
    tables={path.name:read(path)for path in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(v.glob('*/*复核/成品排重.csv')))
    tables['旧排除']=read(one(v.glob('*/*十四辑/已制核查.csv')))
    tables['制作候选与排除']=[r for r in read(one(v.glob('*/*复核/制作候选与排除.csv'))) if r['安排']in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    assert len(tables)==10
    tables['历史总目']=parse(historical(p,'catalog.csv'));tables['云端目录']=list(cat.values());tables['制作总表']=list(jobs.values())
    keys=['澳洲尸妓','澳洲屍妓','澳洲尸伎','髡事志异','髡事誌異',AUTHOR,'thread18509','thread17335','532582952',DIGEST[:12]]
    audit=[['编号','项目范围','行数','涉及项','核对方式']]
    pattern=re.compile('|'.join(map(re.escape,keys)))
    for name,table in sorted(tables.items()):
        hits=[]
        for r in table:
            found=pattern.findall(norm(str(r)))
            if found:
                k=r.get('编号','其他')
                if k!=K:assert set(found)=={AUTHOR}
                hits.append(k)
        expected=['S0027','S0041','S0043','S0045','S0054','S0136'] if name=='云端目录' else [K]if name=='制作总表'else[]
        assert sorted(hits)==expected,name
        audit.append([K,name,len(table),'、'.join(sorted(hits))or'无','按题名、异体、作者账号、原帖及旧入口、发文号和版本指纹'])
    for k in ['S0027','S0041','S0043','S0045','S0136']:
        assert cat[k]['署名']==AUTHOR and cat[k]['分类']==('A'if k=='S0043'else'E')
        assert bool(cat[k]['存本SHA256'])==(k=='S0043')
    return audit
def overlap(v,p,cat,body):
    c=p/'sources/cloud'
    src=norm(body.decode());assert len(src)==1574 and h(src)=='5a6d17d66f96bc5948b94af3f867d7afddc211c52a46c0a22c8b23ff1951f384'
    grams={src[i:i+15]for i in range(len(src)-14)}
    def match(b):
        z=norm(b.decode('utf-8-sig'))
        return any(z[i:i+15] in grams for i in range(len(z)-14))
    inv={x[1]:v/'library'/name for name,x in json.loads((v/'inventory/library.json').read_text()).items()if name.endswith('.txt')and x[2]=='plain'}
    index=one(v.glob('library/*总集/底稿索引.csv'))
    legacy=0;others=0;memo={}
    def check(data,digest):
        assert h(data)==digest
        if digest not in memo:memo[digest]=match(data)
        assert not memo[digest],digest[:12]
    for r in read(index):
        f=index.parent/r['文件']
        if f.is_file():check(f.read_bytes(),r['SHA256']);legacy+=1
    files={}
    for f in (v/'cloud').glob('*/*/*.txt'):files.setdefault(f.parent.name,[]).append(f)
    for k,r in cat.items():
        digest=r['存本SHA256']
        if not digest or k==K:continue
        if digest in memo:assert not memo[digest];others+=1;continue
        pub=c/'text'/k/'manuscript.txt'
        if digest in inv:buf=inv[digest].read_bytes()
        elif pub.is_file()and h(pub.read_bytes())==digest:buf=pub.read_bytes()
        elif k=='S0261':
            hs=[row['校后分件SHA256']for row in read(c/'segments-085.csv')if row['编号']==k]
            buf=b'\n'.join(inv.get(z,v/'cloud/085/S0261/007 校后.txt').read_bytes()for z in hs)
        elif k=='2481-02':
            parts=one(v.glob('library/*总集/历史底稿/24xx/2481 *02 *txt')).read_bytes().splitlines(True)
            skip=set(range(1,5))|set(range(223,247))|{1473,1474}
            buf=b''.join(x for i,x in enumerate(parts,1)if i not in skip)
        else:
            buf=next((f.read_bytes()for f in files.get(k,[]) if h(f.read_bytes())==digest),None)
            assert buf is not None,k
        check(buf,digest);others+=1
    assert legacy==3523 and others==1519
    return [[K,'总集实稿',legacy,'无','归一连续15字'],[K,'第221批其他有指纹选本',others,'无','归一连续15字']]
def verify(v,p,draft=False,snap=None):
    c=p/'sources/cloud';d=v/'cloud/206'/K
    legacy=runpy.run_path(str(c/'check-zhiyi-206.py'))
    args={}if not snap else dict(page=snap/'S0054.tmp',receipt=snap/'S0054.json',older=snap/'S0054-old.json')
    for name,tab in legacy['verify'](v,p,**args).items():
        with (c/(name+'-206.csv')).open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in tab]
    body=(d/'02 整理正文.txt').read_bytes()
    pcs=[(d/f'分章/{i:03}.txt').read_bytes()for i in (1,2)]
    assert body==b''.join(pcs) and h(body)==DIGEST
    assert [len(''.join(t.decode().split()))for t in pcs]==[1805,61]
    assert [len(t.splitlines())for t in pcs]==[55,1]and pcs[0].endswith('。\n'.encode())
    assert len(''.join(body.decode().split()))==1866
    assert read(d/'目录.csv')==[r for r in read(c/'chapters-206.csv')if r['编号']==K]
    assert read(d/'附录目录.csv')==[r for r in read(c/'annex-206.csv')if r['编号']==K]
    cat={r['编号']:r for r in parse(historical(p,'sources/cloud/catalog.csv'))}
    jobs={r['编号']:r for r in parse(historical(p,'production/list.csv'))}
    assert cat[K]['作品']==TITLE and cat[K]['署名']==AUTHOR and cat[K]['存本SHA256']==DIGEST and cat[K]['分类']=='B'
    assert [jobs[K][f]for f in ['可开始制作','已生成音频','已制成视频','已上传B站']]==['待核','未见','未见','未见']
    assert '已向同人作者沟通并取得全部同人文的转载授权'in historical(p,'sources/cloud/review-197.md').decode()
    assert all(cat[k]['分类']=='A'and jobs[k]['可开始制作']=='是'for k in ['2278-04','2514-02'])
    assert '引唱'in jobs['2278-04']['底稿范围'] and '引唱'in jobs['2514-02']['底稿范围']
    if not draft:
        pub=c/'text'/K
        assert (pub/'manuscript.txt').read_bytes()==body
        assert [f.read_bytes() for f in sorted((pub/'chapters').glob('*.txt'))]==pcs
        assert one(r for r in read(c/'ready.csv')if r['编号']==K)['存本SHA256']==DIGEST
        assert one(r for r in read(p/'production/list.csv')if r['编号']==K)['可开始制作']=='是'
    raw=read(d/'原件/532582952.csv')
    src=['']+[r['保留原段']for r in raw]
    assert src[29:37]==['']*8 and len(src)==38
    assert [r['原行SHA256']for r in raw]==[r['原段SHA256']for r in read(c/'zhiyi-lines-206.csv')]
    assert [len(x)for x in pcs]==[5470,184]
    assert [x for x in body.decode().splitlines()if x]==src[1:28]+[src[28][:21]+'。',src[37]]
    response=[(d/f'附录/{j:03}.txt').read_text()for j in(1,2)]
    assert '配了个合适的图'in response[0]and '就这一文'in response[1]
    assert not re.search('禁止|严禁|授权|谢绝|转载|未成年|限阅|未满|法定年龄|付费|不许改编', ''.join(src+response))
    assert not re.search(r'[＊*□█�■]|未成年|未满|岁|少年|少女|孩子|儿童|女童|男童|女孩|男孩|幼年|幼儿|小孩|年龄|年纪|如图|见图|上图|下图|配图|附图',body.decode())
    assert sum(x.count('幼')for x in src)==1 and src[21][6:8]=='老幼'
    assert src[2].startswith('廿余年') and src[9].startswith('俞十年')
    assert src[10][31:35]=='耄耋之年' and src[10][130:135]=='广里，重开'
    assert src[10][140:144]==src[37][4:8]=='天上人间'
    assert src[11].startswith('初，仅女十余，')and src[11][10:12]=='馆中' and src[11][22:26]=='宾客寥寥' and src[11][208:210]=='广里'
    assert src[15][3]=='俞' and src[15].endswith('，')and src[16].endswith('。')
    assert src[18][3:5]=='吴姓' and src[18][16:18]=='同往'and src[18][58]=='返'and src[18][70:]=='不解。'
    assert src[27][81:84]=='可亲往'and src[28][20]=='歌'
    assert src[37].startswith('携此文')and src[37][14:16]=='立省'and src[37][50:52]=='速去'and src[37][53:58]=='勿忘携此文'
    if snap:
        doc=html.fromstring((snap/'S0054.tmp').read_bytes().decode())
        box=one(doc.xpath('//*[@id="post_532582952"]'))
        msg=one(box.xpath('.//*[@id="postmessage_532582952"]'))
        note=one(box.xpath('.//*[contains(@class,"attach_nopermission")]'))
        assert [x.tag for x in msg]==['i']+['br']*39
        assert [(x.sourceline,len((x.tail or '').strip()))for x in msg if x.sourceline>=373]==[(373,25)]+[(j,6)for j in range(374,382)]+[(382,0),(383,61)]
        table=one(msg.xpath('ancestor::table[1]'))
        assert table.getnext()is note and note.sourceline==386 and '登录'in note.text_content()
    tags={2:'历时起点',9:'历时再记，首字原样保留',10:'第131至144位迁址开馆、馆名',11:'第3至6位依馆内人数理解，编辑判断。第23至26位客况，第209至210位同地点',15:'第4位保留原字，末逗号延至下一段',16:'另段承前读完',18:'第4至5位人物，第17至18位同行，第59位返回，末问收束',19:'题诗一引语',21:'第7至8位题诗泛称',24:'题诗二引语',27:'第82至84位劝往',28:'第1至21位照录后收句号',37:'第5至8位回扣第10段馆名，首尾携文，整段独立分件'}
    rows=[['编号','原段','换行所在HTML行','选本行','原段SHA256','复核要点']]
    for z in read(c/'zhiyi-lines-206.csv'):
        i=int(z['原非空段序'])
        tag=tags.get(i,'引唱仅定位'if 29<=i<=36 else '照原段')
        rows.append([K,i,z['前置换行标签HTML行'],z['选本行'],z['原段SHA256'],tag])
    audit=project(v,p,cat,jobs,body)
    audit.extend(overlap(v,p,cat,body))
    return [('notice-project',audit),('notice-lines',rows)]
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private',type=Path);parser.add_argument('public',type=Path)
    parser.add_argument('--draft',action='store_true');parser.add_argument('--snap',type=Path)
    args=parser.parse_args()
    for name,table in verify(args.private,args.public,args.draft,args.snap):
        with (HERE/(name+'-226.csv')).open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in table]
    print('S0054 37段、2件1,866字、2份附录、项目记录及同文核验通过')
