"""复核两书原号番外。python3 check-bonus-397.py 私库或- 公库 [暂存根] [--all]"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE='736967cebb75580498ff1748cf36c70b68cee5a0'
BOOKS={
'S0484':('018','未有实习记','锦瑟',8,8,29305,32191,1391,'96c71bba5a31aed70edbdb8cbe4855a3aa2ab2da9d2963e06eb758f1e2876802','30c88ea8fdb554c5599c2ea72b26adf0759c5681941ed1d6594d4e6b6047f2a7','93aef061138c45e4de684cd91654568a1227009f1e3188fa210a49fbcbb3f4c8'),
'S0553':('017','元老的荒岛生活','森罗万象',21,7,38471,42848,1131,'e8bbe17c283c77f7fc1093271d9eecde1f9490dc4b19771b75d2bf6876605766','b391cb06d3ef97b8c8fc3c97e8e37832679d93caf23b0ad35711b28dd64553a3','f1b987ce8d1ddc2e2532c5d872bb48d71a933e71137633ace3cab80b9051405c')}
PID={'S0484':['532364620'],'S0553':['532309443','532311266']}
KEYS=('未有实习','凤凰老仙','刘未有','元老的荒岛生活','穿越往事','重获新生','乌小嬅','锦瑟','森罗万象','532364620','532309443','532311266')
POINTS={
'532364620':[(1,'原题分列篇号、凤凰老仙及法力无边'),(3,'1655年5月，杭州城外'),(41,'重走老路'),(93,'尝试标记路径'),(141,'还瓶盖'),(153,'交代杭州警察系统后来的传统'),(155,'原标完')],
'532309443':[(1,'原题保留两处相邻空格'),(3,'外出采购请假'),(23,'曲为曲线'),(83,'小嬅迟疑'),(87,'引出下篇，勿单独止读')],
'532311266':[(1,'原题重获新生'),(3,'接上篇末问'),(69,'父女见面'),(71,'切到穿越现场，不补写经过'),(73,'甲板上高歌为叙事动作，无引唱'),(77,'呼应篇题')]}
def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def select(p,k):
    return [r for r in read(p) if r['编号']==k]

def length(b):
    return len(''.join(b.decode().split()))

def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not any(t in data.decode('utf-8-sig')for t in KEYS)
        yield [name,sha(data),0]

def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())

def full_project(v,b):
    root=v/'library/临高启明同人底稿总集'
    rows=read(root/'底稿索引.csv')
    t=norm(b.decode())
    # 15字内必有一段按原库8字步长对齐的完整8字，命中后再查连续15字。
    short={t[i:i+8]for i in range(len(t)-7)}
    long={t[i:i+15]for i in range(len(t)-14)}
    counts={}
    for r in rows:
        if not r['文件']:continue
        raw=(root/r['文件']).read_bytes()
        assert sha(raw)==r['SHA256']
        y=norm(raw.decode('utf-8-sig'))
        k=r['卷号']
        counts[k]=counts.get(k,0)+1
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            assert not any(y[i:i+15]in long for i in range(len(y)-14)),(k,r['原序'])
    assert len(rows)==3555 and sum(counts.values())==3523
    assert [counts[x] for x in ['1010','2025','2565','2753','2844']]==[495,141,1,1,1]

def proof(name,data):
    assert [list(map(str,row))for row in data]==[list(row.values())for row in read(ROOT/f'bonus-{name}-397.csv')],name

def lines(k,folder):
    for x in read(folder/'index.csv'):
        pid=x['发文号'];a=(folder/x['文件']).read_text().splitlines()
        for i,s in POINTS[pid]:
            line=a[i-1];assert line
            yield [k,pid,x['文件'],i,int(x['合读起行'])+i-1,sha(line),s,x['来源']]

def posts(k,p):
    n={'S0484':['532339172','532361472','532361473','532364620'],'S0553':['532290172','532308699','532309443','532311266','532312697','532323016']}
    old={r['发文号']:r for r in select(p/'sources/collection-5-parts.csv',k)}
    for pid in n[k]:
        r=old[pid]
        yield [k,pid,r['楼层'],r['日期'],r['署名'],r['分区'],r['顺序'],r['分件名'],r['非空白字符'],r['分件 SHA-256'],r['阅读地址']]

def history(v,p,k,parts,merged):
    tag,book,author,*_=BOOKS[k]
    d=v/'cloud'/tag/k;lib=v/'library/临高启明同人官坛五辑'
    old=select(lib/'分件行号.csv',k)
    assert select(lib/'分件及出处.csv',k)==select(p/'sources/collection-5-parts.csv',k)
    assert merged==next(d.glob('03 含番外*.txt')).read_bytes()
    for pid,z in zip(PID[k],parts,strict=True):
        row,=[r for r in old if r['发文号或章节号']==pid]
        assert row['来源页图片标签数']=='0'and row['分区']=='附录'
        assert (lib/row['相对路径']).read_bytes()==z==(d/'附录'/f"{int(row['次序']):03}.txt").read_bytes()
        assert sha(z)==row['分件 SHA-256']
    def aux(i):
        x=(d/'附录'/f'{i:03}.txt').read_bytes()
        assert sha(x)==select(p/f'sources/cloud/annex-{tag}.csv',k)[i-1]['SHA256']
        return ['']+x.decode().splitlines()
    toc=aux(1)
    if k=='S0484':
        assert toc[25]==parts[0].decode().splitlines()[0] and '两个单章的番外篇'in aux(2)[11]
    else:
        assert all(s in toc[i]for i,s in [(23,'308699'),(25,'309443'),(27,'311266'),(29,'312697')])
        assert '完结'in aux(6)[1]

def frozen_public(p,bonus):
    index=subprocess.check_output(['git','-C',p,'show',BASE+':sources/cloud/text/index.csv'])
    rows=list(csv.DictReader(io.StringIO(index.decode('utf-8-sig'))))
    assert len(rows)==982 and sum(int(r['正文分件'])for r in rows)==3900
    assert sum(int(r['非空白字符'])for r in rows)==8010841
    keys=set();windows=set()
    for b in bonus:
        a=norm(b.decode())
        keys.update(a[i:i+8]for i in range(len(a)-7))
        windows.update(a[i:i+15]for i in range(len(a)-14))
    with subprocess.Popen(['git','-C',p,'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)as proc:
        for row in rows:
            key=row['编号'];assert row['正文']==key+'/manuscript.txt'
            proc.stdin.write((BASE+':sources/cloud/text/'+row['正文']+'\n').encode());proc.stdin.flush()
            oid,typ,n=proc.stdout.readline().split()
            assert typ==b'blob'
            data=proc.stdout.read(int(n));assert proc.stdout.read(1)==b'\n'and sha(data)==row['选本SHA256']
            y=norm(data.decode())
            if any(y[i:i+8]in keys for i in range(0,len(y)-7,8)):
                assert not any(y[i:i+15]in windows for i in range(len(y)-14)),key
        proc.stdin.close();assert proc.wait()==0

def verify(v,p,stage=None,full=False):
    if not __debug__:raise SystemExit('请启用断言')
    cloud=p/'sources/cloud'
    root=stage or cloud/'text'
    bonus=[]
    proof('posts',(r for k in BOOKS for r in posts(k,p)))
    proof('lines',(r for k in BOOKS for r in lines(k,root/k/'bonus')))
    assert sha((ROOT/'bonus-receipts-397.csv').read_bytes())=='fc434d8cfb877de468185a8c93960c57e716dc750f29da65127e9421b66aedee'
    for k,(tag,title,author,num,after,initial,total,lines_n,h,joined,idx_sha) in BOOKS.items():
        main=cloud/'text'/k
        folder=root/k/'bonus'
        assert sha((folder/'index.csv').read_bytes())==idx_sha
        index=read(folder/'index.csv')
        assert {f.name for f in folder.iterdir()}=={'index.csv',*(x['文件']for x in index)}
        row,=select(p/'production/list.csv',k)
        assert row['作品']==title and row['版本指纹'] in [h,h[:12]]
        for table in ('catalog.csv','ready.csv'):
            q,=select(cloud/table,k)
            assert (q['署名'],q['存本SHA256'],q['非空白字符'])==(author,h,str(initial))
        chunks=sorted((main/'chapters').glob('*.txt'))
        assert len(chunks)==num
        content=[f.read_bytes()for f in chunks]
        data=(main/'manuscript.txt').read_bytes()
        assert b''.join(content)==data and sha(data)==h and length(data)==initial
        for x,t in zip(content,select(cloud/f'chapters-{tag}.csv',k),strict=True):
            assert sha(x)==t['SHA256']
        old=select(p/'sources/collection-5-parts.csv',k)
        annex=select(cloud/f'annex-{tag}.csv',k)
        parts=[]
        for j,(pid,x) in enumerate(zip(PID[k],index,strict=True),1):
            assert x['编号']==k and x['发文号']==pid and x['署名']==author and x['文件']==f'{j:03}.txt'
            assert int(x['接在正文章后'])==after and int(x['合读次序'])==after+j
            a,=[r for r in old if r['发文号']==pid];o=annex[int(x['原附录序'])-1]
            z=(folder/x['文件']).read_bytes();s=z.decode();ls=s.splitlines()
            assert x['来源']==a['阅读地址']==o['来源'] and x['发文时间']==a['日期'] and x['原附录序']==a['顺序']==o['顺序']
            assert sha(z)==x['SHA256']==a['分件 SHA-256']==o['SHA256']
            assert ls[0]==x['分件名']and len(ls)==int(x['止行']) and x['起行']=='1'
            assert length(z)==int(x['非空白字符']) and z.endswith(b'\n')and not z.endswith(b'\n\n')
            assert not any(ls[1::2]) and len(set(ls[::2]))==len(ls[::2])
            assert all(line.count('“')==line.count('”')for line in ls)
            assert s.count('“')=={'532364620':83,'532309443':40,'532311266':30}[pid]
            assert not re.search('[*□�]|待续|未完|插图',s)
            if k=='S0484':assert ls[-1]=='（完）'
            if pid=='532309443':assert '曲线'in ls[22]
            if pid=='532311266':assert '放声高歌'in ls[72] and ls[76].endswith('新生。')
            parts.append(z)
        bonus.extend(parts)
        target=content[:after]+parts+content[after:]
        fulltext=b'\n'.join(x.rstrip(b'\n')+b'\n'for x in target)
        assert sha(fulltext)==joined and length(fulltext)==total and len(fulltext.splitlines())==lines_n
        for x,z in zip(index,parts):
            assert b''.join(fulltext.splitlines(True)[int(x['合读起行'])-1:int(x['合读止行'])])==z
        if k=='S0484':
            r,=select(cloud/'bonus-018.csv',k)
            assert r['主稿SHA256']==h and r['合读SHA256']==joined and r['番外SHA256']==sha(parts[0])
        else:
            for j,(x,z) in enumerate(zip(select(cloud/'sequence-017.csv',k),target,strict=True),1):
                assert int(x['顺序'])==j and x['分件SHA256']==sha(z.rstrip(b'\n')+b'\n') and x['合读本SHA256']==joined
        if not stage:
            toc=(main/'README.md').read_text()
            sums=(main/'SHA256SUMS').read_text().splitlines()
            for f in folder.iterdir():
                name='bonus/'+f.name
                assert name in toc and sha(f.read_bytes())+'  '+name in sums,name
        if str(v)!='-':history(v,p,k,parts,fulltext)
        print(k,'主稿',initial,'番外',len(parts),'件',total-initial,'合读',total,'字',joined[:12],flush=True)
    if str(v)!='-':
        proof('receipts',project_receipts(v))
    if full:
        assert str(v)!='-'
        legacy=subprocess.check_output(['git','-C',p,'show',BASE+':production/list.csv'])
        prod={r['编号']:r for r in csv.DictReader(io.StringIO(legacy.decode('utf-8-sig')))}
        assert all(prod[k][a]=='未见'for k in BOOKS for a in ('已生成音频','已制成视频','已上传B站'))
        assert not any(r['版本指纹']==sha(z)[:12] for r in prod.values() for z in bonus)
        frozen_public(p,bonus)
        full_project(v,b'\n'.join(bonus))
        print('393公开库982份、固定制作表、档案七表及历史总集3523件通过')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private',type=Path);parser.add_argument('public',type=Path)
    parser.add_argument('stage',type=Path,nargs='?');parser.add_argument('--all',action='store_true')
    args=parser.parse_args();verify(args.private,args.public,args.stage,args.all)
