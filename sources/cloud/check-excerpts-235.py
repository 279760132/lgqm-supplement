"""2916 复核。参数为私存根目录、补遗根目录。可加 --snap 回放文件及 --original 原书库。"""
import argparse,csv,hashlib,io,json,re,subprocess,unicodedata
from pathlib import Path

if not __debug__:raise SystemExit('请启用断言')
HERE=Path(__file__).resolve().parent
BASE='b5f467be7071a7dbc9e811690adf332519271040'
K='2916'
DIGEST='9bccffe477463b747378b689923a4568bd49df62edf42806cb103c230ab0dd2f'
TITLE='关于田独开发及奴隶贸易的又一重量级著作《血与骨》的摘录'
AUTHOR='盗泉子'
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
    audit=[['编号','项目范围','记录数','题名及指纹相关','另见署名行数','说明']]
    names={K:['血与骨','血与白骨','帝国的奠基石','田独开发及奴隶贸易','种族主义幽灵','救赎灵魂肉体不论','工业化杀戮','3616159',DIGEST[:12],h(body)[:12]]+[h((v/f'cloud/072/2916/分章/{i:03}.txt').read_bytes())[:12]for i in range(1,5)]}
    for name,table in sorted(tables.items()):
        seq=[(r.get('编号',r.get('卷号','其他')),norm(str(r)))for r in table]
        for k,keys in names.items():
            auth=cat[k]['署名']
            hits=[j for j,t in seq if any(w in t for w in keys)]
            by=[j for j,t in seq if auth in t and not any(w in t for w in keys)]
            assert hits==([K]if name in ['制作总表','历史总目','云端目录']else[])
            audit.append([k,name,len(table),'、'.join(hits)or'无',len(by),'另见署名不单作成品证据'])
    return audit
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
HEAD='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
def scan(root,anchors):
    import tempfile
    def g(*args):return subprocess.check_output(['git','-C',str(root),*args])
    refs=[WIKI,HEAD]
    assert int(g('rev-list','--count',*refs))==141
    objs={r.split(b' ')[0]:r.split(b' ',1)[1]for r in g('rev-list','--objects',*refs).splitlines()if b' 'in r and r.rsplit(b'.',1)[-1]in (b'md',b'txt',b'html',b'json')}
    count=0;hits=[]
    with tempfile.TemporaryFile()as f:
        f.write(b'\n'.join(objs)+b'\n');f.seek(0)
        with subprocess.Popen(['git','-C',str(root),'cat-file','--batch'],stdin=f,stdout=subprocess.PIPE)as proc:
            for k in objs:
                sha,typ,size=proc.stdout.readline().split();assert sha==k
                z=proc.stdout.read(int(size));assert proc.stdout.read(1)==b'\n'
                if typ!=b'blob':continue
                count+=1
                for tag,phrase in anchors.items():
                    if phrase.encode()in z:
                        for j,line in enumerate(z.splitlines(),1):
                            if phrase.encode()in line:hits.append([tag,h(phrase),k.decode(),j,h(line)])
            assert proc.wait()==0
    assert count==30981
    return sorted(hits)
def longest(s,t):
    low=0;high=min(len(s),len(t))+1
    while high-low>1:
        n=(high+low)//2;index={s[j:j+n] for j in range(len(s)-n+1)}
        if any(t[j:j+n]in index for j in range(len(t)-n+1)):low=n
        else:high=n
    return low
def verify(v,p,original=None,snap=None):
    c=p/'sources/cloud';d=v/'cloud/072'/K
    cat={r['编号']:r for r in parse(historical(p,'sources/cloud/catalog.csv'))}
    jobs={r['编号']:r for r in parse(historical(p,'production/list.csv'))}
    assert cat[K]['署名']==AUTHOR and cat[K]['作品']==TITLE and cat[K]['分类']=='B'
    assert [jobs[K][x]for x in ['可开始制作','已生成音频','已制成视频','已上传B站']]==['待核','未见','未见','未见']
    pieces=[(d/f'分章/{i:03}.txt').read_bytes()for i in range(1,6)]
    whole=b''.join(pieces);body=b''.join(pieces[:4])
    assert whole==(d/'02 整理正文.txt').read_bytes()and h(whole)==DIGEST==cat[K]['存本SHA256']
    assert pieces[4]==(c/'text/2916-05/manuscript.txt').read_bytes()and jobs['2916-05']['可开始制作']=='是'
    assert h(body)=='88d01aa09ec1ac61b07379d446641ff1aa14d2eee05b5ba73b2d892b55d7612a'
    assert len(body)==3047 and len(''.join(body.decode().split()))==1010 and len(norm(body.decode()))==917
    chapters=[r for r in read(c/'chapters-072.csv')if r['编号']==K]
    assert [h(t)for t in pieces]==[r['SHA256']for r in chapters]
    a=['']+body.decode().splitlines()
    assert len(a)==27 and not any(a[2::2])
    assert a[1].startswith('需讳言，')and a[1][35:37]=='虽然'and a[1][98:106]=='但是不能这并不能'
    assert a[5].count('观察组')==3 and a[9][16:18]=='慈善'and a[15][12:15]=='麻醉药'
    assert a[19][22:24]=='伪善' and a[21][4:8]=='共同认识' and a[23][40:43]=='东南亚'
    assert all('血与白骨'in a[i]for i in (3,7))and all('血与骨'in a[i]for i in (17,25))
    old=[39,43,50,54,63,65,67,69,73,80,82,84,89]
    page=[458,463,471,476,484,486,487,488,493,501,502,503,508]
    if snap:
        from lxml import html
        data=snap.read_bytes();assert h(data)=='58976c83a1e3c096a8fae45aaf8b0878b625a0576beb6091b5ac841a2ae5b74f'
        nodes={e.sourceline:e for e in html.fromstring(data.decode()).xpath('//*[@id="mw-content-text"]//p')}
        assert [nodes[i].text_content().strip()for i in page]==a[1::2]
        assert nodes[458].text.startswith('需') and not list(nodes[458])
    rows=[['编号','件次','旧库行','回放HTML行','072稿行','性质','行SHA256']]
    for j,(x,y)in enumerate(zip(old,page)):
        i=j*2+1
        rows.append([K,1+(i>=5)+(i>=9)+(i>=19),x,y,i,'题签'if i in (3,7,17,25)else'摘录',h(a[i])])
    compare=[['编号','比对号','关系','第233批音频','前四件归一最长连续同文','比对版本SHA256']]
    inv={row[1]:v/'library'/n for n,row in json.loads((v/'inventory/library.json').read_text()).items()if n.endswith('.txt')and row[2]=='plain'}
    subjects={k for k,r in cat.items()if AUTHOR in r['署名']and k!=K}
    assert len(subjects)==15 and jobs['2430']['已生成音频']=='是'
    for k in sorted(subjects|{'2116'}):
        sha=cat[k]['存本SHA256']
        f=next((f for f in [c/'text'/k/'manuscript.txt',inv.get(sha,d/'无'),*(v/'cloud').glob('*/'+k+'/*.txt')]if f.is_file()and h(f.read_bytes())==sha),None)
        assert f,k
        t=f.read_text();z=['']+t.splitlines();n=longest(norm(body.decode()),norm(t))
        if k=='2430':assert z[17][32:36]=='欧洲战奴'and z[31][18:24]=='静脉注射空气'
        if k=='2601':assert z[19][86:90]=='不曾讳言'
        if k=='2116':assert z[91][147:149]=='杜雯'and z[91][160:164]=='甲子煤矿'
        compare.append([K,k,'异署近句'if k=='2116'else'本篇另复'if k=='2916-05'else'同署另稿',jobs[k]['已生成音频'],n,sha])
    audit=project(v,p,cat,jobs,body)
    result=[('excerpt-lines',rows),('excerpt-project',audit),('excerpt-compare',compare)]
    if original:
        def src(t):return ['']+subprocess.check_output(['git','-C',str(original),'show',WIKI+':data/wikitext/'+t+'.txt']).decode().splitlines()
        lines=src(TITLE)
        assert [lines[j]for j in old]==a[1::2]
        assert '3616159'in lines[14]and '2011-04-12'in lines[19]and '部分转正'in lines[28]
        assert '3632343'in src(cat['2430']['作品'])[14]and '2011-05-01'in src(cat['2430']['作品'])[19]
        anchors={'序言起句':a[1][4:11],'序言句中':'奴隶贸易的形式','序言句末':'田独的每一块','题签名甲':'血与白骨','题签副题':'帝国的奠基石','题名':'关于田独开发','入口':'3616159','相似词尾':'奴隶的冤魂'}
        found=scan(original,anchors)
        result.append(('excerpt-history',[['位置','检索片段SHA256','Git对象','行号','行SHA256']]+found))
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('private','public','--original','--snap'):ap.add_argument(k,type=Path)
    args=ap.parse_args()
    for name,rows in verify(args.private,args.public,args.original,args.snap):
        with (HERE/(name+'-235.csv')).open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows]
    print('2916 前四件1,010字、另复及16项对照核合。回放复验',bool(args.snap),'旧库复验',bool(args.original))
