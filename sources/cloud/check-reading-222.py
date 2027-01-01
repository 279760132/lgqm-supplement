"""S0060 复核。参数为私存根目录、补遗根目录。合并前加 --draft，另可用 --snap 存页目录。"""
import argparse,csv,hashlib,io,json,re,runpy,subprocess,unicodedata
from pathlib import Path
from lxml import html
if not __debug__:raise SystemExit('请启用断言')
HERE=Path(__file__).resolve().parent
BASE='d413a1659154e5b5d020c51f29281eb3dd866db7'
K='S0060'
DIGEST='a6d098c926ce436f77d946e23bac088b1e39d32958b1bff6fabbec8be4c2e015'
TITLE='临高生产力高度发展后杀手和他的女情报员的孽缘'
AUTHOR='城管中的城管'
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
    keys=[TITLE,AUTHOR,'ai刘备','杀手和他的女情报员','杀手与女情报员','杀手和女情报员','女情报员的孽缘','林晚晴','陈默','22112','532652350',DIGEST[:12]]
    audit=[['编号','项目范围','行数','涉及项','核对方式']]
    for name,table in sorted(tables.items()):
        hits=[]
        for r in table:
            span=str(r).casefold()
            if any(k in span for k in keys):hits.append(r.get('编号','其他'))
        assert hits==([K]if name in ('云端目录','制作总表')else[]),name
        audit.append([K,name,len(table),'、'.join(hits)or'无','按原题、简称、署名、两名角色、主题号、发文号和版本指纹'])
    return audit
def overlap(v,p,cat,body):
    c=p/'sources/cloud'
    src=norm(body.decode());assert len(src)==1377 and h(src)=='deea903889d88a09d7ad92c935f79cff23e2876622cd87d22474bd1984b32241'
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
    assert legacy==3523 and others==1517
    return [[K,'总集实稿',legacy,'无','归一连续15字'],[K,'第220批其他有指纹选本',others,'无','归一连续15字']]
def verify(v,p,draft=False,snap=None):
    c=p/'sources/cloud';d=v/'cloud/211'/K
    legacy=runpy.run_path(str(c/'check-agent-211.py'))
    legacy['check'](d.parent,snap,v)
    body=(d/'02 整理正文.txt').read_bytes()
    assert body==(d/'分章/001.txt').read_bytes() and h(body)==DIGEST
    assert len(''.join(body.decode().split()))==1579
    assert read(d/'目录.csv')==[r for r in read(c/'chapters-211.csv')if r['编号']==K]
    assert read(d/'附录目录.csv')==[r for r in read(c/'annex-211.csv')if r['编号']==K]
    cat={r['编号']:r for r in parse(historical(p,'sources/cloud/catalog.csv'))}
    jobs={r['编号']:r for r in parse(historical(p,'production/list.csv'))}
    assert cat[K]['作品']==TITLE and cat[K]['署名']==AUTHOR and cat[K]['存本SHA256']==DIGEST and cat[K]['分类']=='B'
    assert [jobs[K][f]for f in ['可开始制作','已生成音频','已制成视频','已上传B站']]==['待核','未见','未见','未见']
    assert '已向同人作者沟通并取得全部同人文的转载授权'in historical(p,'sources/cloud/review-197.md').decode()
    assert all(cat[k]['分类']=='A'and jobs[k]['可开始制作']=='是'for k in ['S0066','2111'])
    assert '刘备'in jobs['S0066']['底稿依据'] and '暴力'in jobs['2111']['底稿依据']
    assert cat['2625']['分类']=='H'and '法定年龄'in jobs['2625']['底稿依据']
    if not draft:
        pub=c/'text'/K
        assert (pub/'manuscript.txt').read_bytes()==(pub/'chapters/001.txt').read_bytes()==body
        assert one(r for r in read(c/'ready.csv')if r['编号']==K)['存本SHA256']==DIGEST
    aux=[None]+[(d/f'附录/{j:03}.txt').read_text().splitlines()for j in range(1,6)]
    assert aux[1][0]=='AI刘备，'+TITLE and '2026-5-15 22:01'in aux[1][1]
    assert '《堕落天使》'in aux[2][0]and '角色'in aux[2][0]
    assert '没有下一章'in aux[4][1]and '完整短篇'in aux[4][1]
    assert aux[4][2].startswith('如果')and aux[4][2][14:16]=='AI'and '临高宇宙'in aux[4][2]
    assert aux[4][2][96:101]=='他们的孩子' and aux[4][4].startswith('这张图')and aux[4][4][11:13]=='少女'
    assert not re.search('禁止|严禁|授权|谢绝|转载|未成年|限阅|未满|法定年龄|付费|不许改编',body.decode()+''.join(''.join(z)for z in aux[1:]))
    assert not re.search(r'[＊*□█�■]|唱|歌|吟|未成年|未满|岁|少年|少女|孩子|儿童|女童|男童|女孩|男孩|幼年|幼儿|中学|上学|小孩|年龄|年纪',body.decode())
    assert body.decode().count('曲')==1 and '曲线'in body.decode()
    a=['']+body.decode().splitlines()
    assert len(a)==24 and len(set(a[1:]))==23 and all(a[1:])
    node=html.fromstring((d/'原帖/532652350.html').read_bytes().decode())
    assert not node.xpath('.//img|.//a|.//blockquote')
    ts=list(node.iter())
    assert ts[51].tag=='font'and ts[51].getparent()is node and ts[51].tail.strip()==a[18]
    assert ts[53].tag=='br'and ts[53].getparent()is node and ts[53].tail.strip()==a[19]
    assert ts[56].tag=='font'and ts[56].text==a[20]
    assert ts[27].tag=='font'and ts[27].text==a[8]
    assert [(j,t.count('“'))for j,t in enumerate(a)if '“'in t]==[(4,1),(6,2),(11,2),(14,2),(15,2),(21,1),(22,2)]
    assert a[15].count('‘')==1 and sum(x.count('‘')for x in a)==1
    assert [(j,m.start()+1)for j,t in enumerate(a)for m in re.finditer('？',t)]==[(5,59),(5,71),(8,9),(11,5),(11,30),(12,24),(12,39),(12,51)]
    assert a[3][31:33]=='陈默' and a[3][39:43]=='死亡陷阱' and a[4][92:96]=='向她走来'
    assert a[5][71:73]=='陈默'and a[5][75:80].endswith('胡思乱想')
    assert a[7].startswith('话未说完') and a[8][5:7]=='回来'and a[8][9:12]=='林晚晴'
    assert a[11][7:9]=='开口' and a[12][18:23]=='她能说什么'
    assert a[18].startswith('陈默故意') and a[18][74:76]=='目的'
    assert a[19].startswith('林晚晴，') and a[19][4]==a[19][14]=='我'and a[19][9]==a[19][18]=='你'
    assert not re.search('说|叫|喊|问|答|听见|开口|出声|耳边|低语|“|”',''.join(a[17:21]))
    assert a[20][1]=='他'and a[20][12:15]=='林晚晴'and a[20][85:87]=='陈默'
    assert a[22][90:92]=='低语' and a[22][93]=='“'
    marks={3:'人物重现及往事背景',4:'趋近动作与有声话语',5:'无引号两问，后接思绪标记',6:'引语后第7段明记话未说完',7:'话语中断',8:'第1至9位问句，第6位回照字读',11:'开口提示夹在两段有声问句之间',12:'三问无外引',14:'说话提示',15:'两组外引及一组内引',18:'陈默及目的提示',19:'称呼与我、你，独立内心段属编辑判断',20:'第三人称接回叙述',21:'引语重现',22:'回忆与当下低语分列',23:'收尾'}
    lines=[['编号','整理段','去空白字数','外引号对数','内引号对数','问号位置','原段SHA256','复核要点']]
    for i,t in enumerate(a[1:],1):
        stack=[]
        for mark in re.findall('[“”‘’]',t):
            if mark in '“‘':stack.append(mark)
            else:assert stack.pop()=={'”':'“','’':'‘'}[mark]
        assert not stack
        lines.append([K,i,len(''.join(t.split())),t.count('“'),t.count('‘'),'、'.join(str(m.start()+1)for m in re.finditer('？',t)),h(t),marks.get(i,'原段照存')])
    audit=project(v,p,cat,jobs,body)
    audit.extend(overlap(v,p,cat,body))
    return [('readings',lines),('reading-project',audit)]
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private',type=Path);parser.add_argument('public',type=Path)
    parser.add_argument('--draft',action='store_true');parser.add_argument('--snap',type=Path)
    args=parser.parse_args()
    for name,table in verify(args.private,args.public,args.draft,args.snap):
        with (HERE/(name+'-222.csv')).open(encoding='utf-8-sig',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in table]
    print('S0060 23段、1,579字、12组外引、5份附录、项目内制作与同文核验通过')
