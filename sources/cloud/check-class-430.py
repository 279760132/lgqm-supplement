"""第430批 董亦直《开学了》合稿、回退、异作校记及项目排重。"""
from pathlib import Path
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
if not __debug__:raise SystemExit('请启用断言')
ROOT=Path(__file__).resolve().parent
K='S0638'
BASE='af6ed0c08798195d13428e3b514c3dc3eca60deb'
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
OLD='fee71cdb7833441579573b0c1bee4df5f632220f1a099e5e7397996da76d0c25'
NEW='e29b7be09e4fb43186887712cf530a085975a80f699fd8f89fa8c8e68470f788'
def h(x):return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def get(p,r,f):return subprocess.check_output(['git','-C',str(p),'show',r+':'+f])
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def history(v,body):
    t=norm(body.decode());idx,=v.glob('library/*总集/底稿索引.csv')
    short={t[i:i+8]for i in range(len(t)-7)}
    long={t[i:i+15]for i in range(len(t)-14)}
    n=0
    for z in read(idx.read_bytes()):
        if not z['文件']:continue
        raw=(idx.parent/z['文件']).read_bytes()
        assert h(raw)==z['SHA256']
        y=norm(raw.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            assert not any(y[i:i+15]in long for i in range(len(y)-14)),(z['卷号'],z['原序'])
    assert n==3523
    print('历史总集',n)
def build(p,v,w=None):
    def tab(f):return read(get(p,BASE,'sources/'+f+'.csv'))
    jobs={r['编号']:r for r in read(get(p,BASE,'production/list.csv'))}
    cat={r['编号']:r for r in tab('cloud/catalog')}
    assert jobs[K]['可开始制作']=='待核'and jobs[K]['版本指纹']==OLD[:12] and cat[K]['分类']=='B'
    assert {k for k,r in jobs.items()if '开学'in r['作品']}=={K,'S0082'}
    assert all(jobs[K][z]=='未见'for z in ('已生成音频','已制成视频','已上传B站'))
    assert jobs['S0654']['已生成音频']=='是'and '2/2'in jobs['S0654']['制作范围']and cat['S0604']['分类']=='D'
    assert cat[K]['署名']==cat['S0404']['署名']==cat['S0443']['署名']=='董亦直'
    follow=tab('continued-parts')
    oldrefs=[r for r in follow if r['编号']==K];note=oldrefs.pop()
    assert [z['楼层']for z in oldrefs]==['1','9','12','14','21']
    assert note['发文号']==oldrefs[-1]['发文号']=='532220260'
    assert note['摘取及分件说明']=='原楼第 23–25 行'
    evidence=[];trials=[];parts=[];toc=[];spans=[];orig=[]
    def point(k,pid,edition,b,i,j,word,why,url):
        t=b.decode().splitlines()[i-1];assert t.startswith(word,j-1),(k,i,j,word)
        evidence.append(dict(编号=k,发文号=pid,版本=edition,行=i,首位=j,定位词=word,判据=why,行SHA256=h(t),版本SHA256=h(b),来源=url))
    d=v/'cloud/013'/K
    ann=(d/'附录/001.txt').read_bytes()
    assert h(ann)==note['整理后 SHA256']
    point(K,'532220260','013附录一',ann,1,1,'完结','末楼作者说明独立保存',note['原帖位置'])
    ch=[r for r in tab('cloud/chapters-013')if r['编号']==K];assert len(ch)==len(oldrefs)==5
    for n,(r,c)in enumerate(zip(oldrefs,ch),1):
        b=(d/f'分章/{n:03}.txt').read_bytes()
        assert h(b)==c['原分件SHA256']==c['整理SHA256']==r['整理后 SHA256']
        assert c['发文号或分区']==r['发文号'] and c['来源']==r['原帖位置']
        x=b.replace(b'**','兼职'.encode())+(b'\n'if n<5 else b'')
        assert len(''.join(x.decode().split()))==int(c['整理字符'])
        orig.append(b);parts.append(x)
        toc.append(dict(编号=K,顺序=str(n),分件名=c['题名'],起行=c['起行'],止行=str(int(c['止行'])+(n<5)),非空白字符=c['整理字符'],SHA256=h(x),来源=c['来源']))
        spans.append(dict(编号=K,顺序=n,发文号=r['发文号'],楼层=r['楼层'],日期=r['日期'],起行=c['起行'],原止行=c['止行'],新止行=toc[-1]['止行'],非空白字符=c['整理字符'],原分件SHA256=h(b),新分件SHA256=h(x),来源=c['来源']))
    assert toc[2]['非空白字符']==toc[3]['非空白字符']=='1308'and norm(parts[2].decode())!=norm(parts[3].decode())
    old=b'\n'.join(orig);new=b''.join(parts)
    assert old==(d/'02 整理正文.txt').read_bytes()==(d/'00 存本.txt').read_bytes()
    assert h(old)==OLD==cat[K]['存本SHA256'] and h(new)==NEW
    assert new.decode().count('兼职')==1 and new.decode().replace('兼职','**').encode()==old
    a=old.decode().splitlines();z=new.decode().splitlines()
    assert len(a)==len(z)==89 and [i+1 for i,(l,r)in enumerate(zip(a,z)) if l!=r]==[11]
    assert a[10][129:131]=='**' and old.count(b'*')==2
    assert len(''.join(new.decode().split()))==6778 and len(new)==20411
    assert new.decode().count('“')==20 and all(s.count('“')==s.count('”') and s.count('‘')==s.count('’') for s in z)
    assert not re.search('[＊*□█�]|[xX]{2}|图|唱|歌',new.decode())
    assert len(set(x for x in z if x))==45
    for i,word,why in [(11,'全职','新校用人'),(11,'**','来本校授课的机会下降'),(23,'十分稀缺','教师短缺'),(25,'骨干学生','分担事务'),(37,'全职元老','全职人员与其他元老分开写'),(47,'元老教师','分赴广州和外县'),(49,'回到自己的办公室','对照47'),(75,'王保儿','与作者完结说明所说人物相符'),(89,'见面会结束','结局')]:
        c,=[c for c in ch if int(c['起行'])<=i<=int(c['止行'])]
        point(K,c['发文号或分区'],'013正文',old,i,a[i-1].index(word)+1,word,why,c['来源'])
    for i,x,y,why in [(11,'**','兼职','编辑推校，同段全职对举及2295遮字对照，非本篇原字实证'),(11,'**','兼课','异读，强调授课行为'),(11,'**','代课','异读，未特指顶替哪位老师'),(11,'**','兼任','异读，强调同时任职'),(15,'久侯','久候','门外等待，hóu备读hòu'),(29,'承若','承诺','19行承诺及27行答应，ruò备读nuò'),(47,'会办公室','回办公室','49行已回到办公室，huì备读huí'),(61,'像让','想让','55及59行家长希望子弟出仕，xiàng备读xiǎng'),(75,'留下','流下','落泪语境，同音'),(85,'更多的确实','更多的却是','与愤怒相比更多无奈，可保留确实连读'),(87,'仿徨','彷徨','听到老人声音前踌躇，依彷徨读'),(89,'来时','开始','返校之际，或理解为来时，原形保留')]:
        b=old if i==11 else new
        l=b.decode().splitlines(True);line=l[i-1]
        assert line.count(x)==1
        t=line.replace(x,y,1);j=line.index(x)
        l[i-1]=t;trial=''.join(l).encode();l[i-1]=t[:j]+x+t[j+len(y):]
        assert ''.join(l).encode()==b
        if i==11 and y=='兼职':assert trial==new
        trials.append(dict(编号=K,正文行=i,首位=j+1,原字=x,拟读=y,处理='入选' if trial==new else '仅备读',依据=why,原行SHA256=h(line.rstrip('\n')),试读行SHA256=h(t.rstrip('\n')),回退全篇SHA256=h(b),单处试读SHA256=h(trial)))
    inv={x[1]:v/'library'/name for name,x in json.loads((v/'inventory/library.json').read_text()).items()if name.endswith('.txt') and x[2]=='plain'}
    def proof(tabname,pid,sig,i,word,why,j=None):
        rows=follow if tabname=='continued'else tab('collection-'+tabname+'-parts')
        ref,=[r for r in rows if pid in r.values()and any(x.startswith(sig)for x in r.values())]
        digest,=[t for t in ref.values()if t.startswith(sig)]
        b=inv[digest].read_bytes()
        assert h(b)==digest
        url=ref.get('原帖位置')or ref['阅读地址']
        l=b.decode().splitlines()[i-1]
        point(ref['编号'],pid,'官坛分件',b,i,j or l.index(word)+1,word,why,url)
        return b
    key=proof('continued','532229900','1cce56f9',79,'兼职','第六节已按历史稿拟校的明字，用原校勘表核星号，不当原楼明字',44)
    ln=key.decode().splitlines()[78]
    assert len(''.join(key.decode().split('兼职')[0].split()))+1==2505
    rec,=(v/'library').glob('*/大图书馆五处拟校.csv')
    assert h(rec.read_bytes())=='fda771a85113b3d8c62d440b822876d48d6d21f5c645cd5d71ce4f495e196607'
    rr,=[r for r in read(rec.read_bytes())if r['章序']=='6']
    assert [rr[x]for x in ['编号','楼层','本楼去空白后字位','原符号','对照字','旧稿起行','旧稿末行']]==['2295','44','2505','**','兼职','502','657']
    assert rr['论坛楼层'].endswith('#pid532229900')
    row=next(r for r in follow if r['编号']=='2295'and r['顺序']=='6'and r['分区']=='正文')
    assert row['摘取及分件说明']=='仅在历史稿对应位置拟校遮字'
    for origin,b,i in [('旧总集',inv['7074e0a1fad438cf5157145aed6e7c3408f0d05c42fb03f465f0398de9144258'].read_bytes(),581),('011正文',(v/'cloud/011/2295/02 整理正文.txt').read_bytes(),571)]:
        assert b.decode().splitlines()[i-1]==ln
        point('2295','532229900',origin,b,i,44,'兼职','对应旧书库616行，非本篇异本',rr['历史稿来源']+'#L616')
    assert h(ln)=='3b35812977124630f0a846f0b5a13bb217e7383be72b9ddb6298eac97e6417c1'
    if w:assert get(w,WIKI,'data/wikitext/大图书馆袭击事件.txt').decode().splitlines()[615]==ln
    aux=proof('3','532197005','0cb8ae8d',27,'**','故事三留附录，与现选已制两篇不同；技校与工作并举，打工亦可',10)
    assert aux==(v/'cloud/055/S0654/附录/003.txt').read_bytes()==(v/'cloud/016/S0654/分章/003.txt').read_bytes()
    assert h((v/'cloud/055/S0654/02 整理正文.txt').read_bytes())==cat['S0654']['存本SHA256']
    for j in (337,351):
        t=proof('continued','532240003','250d7422',3,'**','促销季工作，两处均可有别解，不能互证为同一词',j)
        assert t.decode().splitlines()[2]==(v/'cloud/035/S0604/02 整理正文.txt').read_text().splitlines()[2]
    for tabname,pid,sig,i,word,why in [('5','532240080','4dca76c8',21,'打工','同日别篇用字，不能据此推断过滤规则'),('12','532186167','cc9e1f3e',9,'代课','同署异作可见代课'),('12','532464385','b27af270',17,'兼职还是全职','同署后作讨论部门设置'),('5','532301586','ece73ffc',33,'一个全职、一个兼职','教师人数算法'),('9','532306675','80cb2734',15,'元老代课老师','异作同段另有兼职'),('9','532306675','80cb2734',15,'尤其是兼职','胡元老论授课，代课与兼职同段可见'),('9','532523009','daa8910b',19,'兼职教师','同一学校，后发异作')]:
        proof(tabname,pid,sig,i,word,why)
    terms=[K,'开学了','董亦直','戴瑜','thread-3215-',OLD[:12],NEW[:12]]+[c['发文号或分区']for c in ch]+[h(x)[:12]for x in parts+orig]
    files=[f for f in (v/'records/audio').glob('*')if f.suffix in ['.csv','.json']]
    assert len(files)==7
    for f in files:
        s=f.read_text(encoding='utf-8-sig')
        if f.suffix=='.json':s=json.dumps(json.loads(s),ensure_ascii=False)
        assert not [x for x in terms if x in s],f.name
        if f.name=='逐集视频.csv':
            assert [(r['卷号'],r['分P'])for r in read(f.read_bytes())if re.search('戴嫣|开学',r['标题'])]==[('2003','17'),('2003','73'),('2004','81')]
    return {'class-parts-430.csv':spans,'class-evidence-430.csv':evidence,'class-readings-430.csv':trials},toc,parts,new
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for key in ('public','private'):ap.add_argument(key,type=Path)
    ap.add_argument('--draft',type=Path);ap.add_argument('--original',type=Path);ap.add_argument('--all',action='store_true')
    args=ap.parse_args()
    tables,toc,parts,body=build(args.public,args.private,args.original)
    for file,rows in tables.items():
        assert read((ROOT/file).read_bytes())==[{k:str(v)for k,v in r.items()}for r in rows],file
        print(file,len(rows))
    if args.draft:
        f=args.draft/'02 整理正文.txt';folder=args.draft/'分章'
        assert read((args.draft/'目录.csv').read_bytes())==toc
    else:
        c=args.public/'sources/cloud';d=c/'text'/K;f=d/'manuscript.txt';folder=d/'chapters'
        assert [r for r in read((c/'chapters-430.csv').read_bytes())if r['编号']==K]==toc
        for tab in ('catalog','ready'):
            entry,=[r for r in read((c/(tab+'.csv')).read_bytes())if r['编号']==K]
            assert entry['存本SHA256']==NEW and entry['分类']=='A'
    assert f.read_bytes()==body and [f.read_bytes()for f in sorted(folder.glob('*.txt'))]==parts
    if args.all:history(args.private,body)
    print(K,'6778字，五件合并与回退通过',h(body))
