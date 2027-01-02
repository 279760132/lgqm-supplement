"""第432批 董亦直《命运的相逢》合稿、回退、异作校记及项目排重。"""
from pathlib import Path
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
if not __debug__:raise SystemExit('请启用断言')
ROOT=Path(__file__).resolve().parent
K='S0635'
BASE='b422c2e2fb153b876236eee0c9327e771e5a46fa'
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
NEW='8144d7294fbe1a976494752f22d62cdea399c06213b0f703b96a78bb34c409dd'
OLD='d932c7e1979331c83aa09eb160f8be4699edc2c03b3021a1b1335bf10cd928d6'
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
def build(p,v,w=None,north=None):
    def tab(f):return read(get(p,BASE,'sources/'+f+'.csv'))
    jobs={r['编号']:r for r in read(get(p,BASE,'production/list.csv'))}
    cat={r['编号']:r for r in tab('cloud/catalog')}
    proofs=[];cases=[];spans=[];parts=[];toc=[];fixes=[];bodies={};pieces={}
    terms=['命运相逢','伊斯特维斯','林拓海','林托海','董亦直','王赐的最期','五仙观的聊天','杜易斌','69学社','96学社',NEW[:12]]
    assert {k for k,r in jobs.items()if re.search('命运的?相逢|王赐的最期|五仙观的聊天',r['作品'])}=={K,'S0183','S0600'}
    for k,batch,n in [(K,'016',10),('S0183','016',6),('S0600','079',31)]:
        d=v/'cloud'/batch/k
        refs=[r for r in tab('cloud/chapters-'+batch)if r['编号']==k]
        bs=[f.read_bytes()for f in sorted((d/'分章').glob('*.txt'))]
        b=(d/'02 整理正文.txt').read_bytes()
        assert len(bs)==len(refs)==n and b''.join(bs)==b
        assert [h(x)for x in bs]==[r['SHA256']for r in refs]
        assert jobs[k]['可开始制作']=='待核'and cat[k]['分类']=='B'
        assert all(jobs[k][z]=='未见'for z in ('已生成音频','已制成视频','已上传B站'))
        assert jobs[k]['版本指纹']==h(b)[:12]and h(b)==cat[k]['存本SHA256']
        bodies[k]=b;pieces[k]=bs;terms.extend([k,cat[k]['作品'],h(b)[:12]])
    def add(k,num,pid,date,rl,ol,ow,word,star,plain,origin,url,reference,why):
        j=plain.index(word)
        assert star==plain[:j]+'**'+plain[j+2:]
        proofs.append(dict(编号=k,件=num,发文号=pid,日期=date,官坛分件行=rl,行内首位=j+1,原形='**',异本明字=word,原形依据=origin,去空白字位=ow,异本行=ol,原形行SHA256=h(star),明字行SHA256=h(plain),作用=why,原楼=url,异本=reference))
    oldtable,=(v/'library').glob('*/六处异本拟校.csv')
    for k,num,ln,rline,j,word,ol in [('S0358',2,23,41,98,'高潮',48),('2846',1,63,63,22,'火辣',96)]:
        z,=[r for r in read(oldtable.read_bytes())if r['编号']==k and r['对照用字']==word]
        r,=[x for x in tab('forum-chapters')if x['编号']==k and x['阅读地址']==z['原楼']and x['顺序']==str(num)and x['分区']=='正文']
        folder,=(v/'library').glob('*/分书/'+k+' *')
        t=(folder/'对照/原楼整理稿.txt').read_text().splitlines()[rline-1]
        f,=(folder/'分件').glob(f'{num:03} *.txt');b=f.read_bytes()
        x=b.decode().splitlines()[ln-1]
        assert h(t)==z['原行SHA256']and h(x)==z['校后行SHA256']and h(b)==r['校读分件 SHA-256']
        assert t[j-1:j+1]=='**' and int(z['分件行'])==ln
        assert z['参照来源'].endswith('#L'+str(ol))
        if k=='2846':
            assert '**辣的'in t and '火辣辣的'in x
            if w:assert get(w,WIKI,'data/wikitext/阿贵正传.txt').decode().splitlines()[ol-1]==x
        else:
            if north:assert get(north,NORTH,'content/beichao/790612.md').decode().splitlines()[ol-1]==x
        add(k,num,r['章节号或发文号'],r['页面时间'],ln,ol,'',word,t,x,'原楼整理稿第%d行及六处异本拟校'%rline,z['原楼'],z['参照来源'],'同站双星与对应异本均可核，非本篇原文')
    previous,=(v/'library').glob('*/大图书馆五处拟校.csv')
    assert h(previous.read_bytes())=='fda771a85113b3d8c62d440b822876d48d6d21f5c645cd5d71ce4f495e196607'
    base,=(v/'library').glob('*总集/历史底稿/22xx/2295*.txt')
    for num,wl,bl,cl,pl,ol,pos,sense in [(2,212,177,167,15,747,167,'情绪刺激，名词'),(12,1320,1285,1275,17,786,237,'脚踝受刺激，动词')]:
        z,=[r for r in read(previous.read_bytes())if r['章序']==str(num)and r['对照字']=='刺激']
        assert int(z['本楼去空白后字位'])==ol and z['原符号']=='**'
        rr,=[r for r in tab('continued-parts')if r['编号']=='2295'and r['顺序']==str(num)and r['分区']=='正文']
        assert rr['原帖位置']==z['论坛楼层']
        f,=(v/'library').glob(f'*/分书/2295 */分件/{num:03} *.txt')
        assert h(f.read_bytes())==rr['整理后 SHA256']
        full=f.read_text();t=full.splitlines()[pl-1]
        assert t==base.read_text().splitlines()[bl-1]==(v/'cloud/011/2295/02 整理正文.txt').read_text().splitlines()[cl-1]
        assert t.index('刺激')+1==pos and len(''.join(full.split('刺激')[0].split()))+1==ol
        if w:assert get(w,WIKI,'data/wikitext/大图书馆袭击事件.txt').decode().splitlines()[wl-1]==t
        add('2295',num,rr['发文号'],rr['日期'],pl,wl,ol,'刺激',t.replace('刺激','**',1),t,'五处拟校表指位，原形行指纹依表反算',rr['原帖位置'],z['历史稿来源']+'#L'+str(wl),sense+'。旧总集%d、011稿%d'%(bl,cl))
    d=v/'cloud/016'/K;old=bodies[K];ls=old.decode().splitlines(True)
    assert h(old)==OLD and old==(d/'00 存本.txt').read_bytes()
    assert len(ls)==205 and ls[-1].strip()=='完' and old.count(b'*')==6
    assert len(set(s for s in ls if s.strip()))==103
    assert ls[62][14:39]=='8点钟方向，距离大概XXXXX，速度约为XXXX。'
    assert '浓烟'in ls[60]and '海盗'in ls[64] and '旗舰旗语'in ls[88] and '跳海'in ls[124]
    assert old.count(b'X')==9 and not re.search('[0-9十百一二三四五六七八九]海里|航程|每小时|每秒',old.decode())
    assert old.decode().count('林拓海')==58 and old.decode().count('林托海')==5
    assert '表弟'not in old.decode() and '表亲'in ls[168] and '表哥'in ls[198]
    assert '格外的冷'in ls[144] and '围观'in ls[144] and '害羞'in ls[144] and '哆嗦'in ls[156] and '清醒'in ls[156]
    assert '争吵'in ls[42]and '第二发'in ls[42]and '争吵和咒骂'in ls[58]
    target={43:'高潮',145:'火辣',157:'刺激'}
    for z in tab('cloud/senses-336'):
        i=int(z['行']);j=int(z['首位'])-1
        l=ls[i-1].rstrip('\n');assert h(l)==z['原行SHA256']
        assert l.startswith(z['原形'],j)
        s=l[:j]+z['备校']+l[j+len(z['原形']):];assert h(s)==z['试读行SHA256']
        if i in target:
            assert target[i]==z['备校']
            ls[i-1]=s+'\n'
        else:assert z['原形']=='托' and z['备校']=='拓'
    new=''.join(ls).encode()
    assert h(new)==NEW and len(new)==42068 and len(''.join(new.decode().split()))==13977
    assert new.decode().count('“')==42 and all(l.count('“')==l.count('”')for l in ls)
    assert not re.search('[＊*█□�]|见图|如图|附图|上图|下图',new.decode())
    assert [i for i,l in enumerate(ls,1)if '唱'in l]==[15]and '水鸟在欢唱'in ls[14]
    srcs=[x for x in tab('collection-12-parts')if x['编号']==K]
    assert len(srcs)==12 and [x['楼层或旧稿行']for x in srcs[9:]]==['66','64','73']
    for f,r,key in zip(('001','002'),srcs[10:],('表弟','暂时没有写出来')):
        t=(d/'附录'/(f+'.txt')).read_bytes()
        assert h(t)==r['分件 SHA-256'] and key in t.decode()
    ch=[c for c in tab('cloud/chapters-016')if c['编号']==K]
    for j,(b,c,r)in enumerate(zip(pieces[K],ch,srcs),1):
        orig=b[:-1]if j<10 else b
        assert h(orig)==c['原分件SHA256']==r['分件 SHA-256']
        assert c['来源']==r['阅读地址']
        x=''.join(ls[int(c['起行'])-1:int(c['止行'])]).encode();parts.append(x)
        assert (x!=b)==(j in (3,8,9))
        toc.append(dict(编号=K,顺序=str(j),分件名=c['分件名'],起行=c['起行'],止行=c['止行'],非空白字符=c['非空白字符'],SHA256=h(x),来源=c['来源']))
        spans.append(dict(编号=K,顺序=j,楼层=r['楼层或旧稿行'],发文号=r['发文号或旧稿定位'],日期=r['日期'],起行=c['起行'],止行=c['止行'],非空白字符=c['非空白字符'],原分件SHA256=h(orig),整理前SHA256=h(b),选本件SHA256=h(x),来源=c['来源']))
    assert b''.join(parts)==new
    for r in tab('cloud/evidence-336'):
        if r['编号']!=K:continue
        c,=[z for z in srcs[:10]if r['分件SHA256']==z['分件 SHA-256']]
        assert c['分件署名']==r['发文号']=='董亦直' and c['发文号或旧稿定位']==r['署名']
        j=int(c['顺序']);b=pieces[K][j-1];i=int(r['分件行'])
        l=b.decode().splitlines()[i-1];assert h(l)==r['行SHA256']and l.startswith(r['定位词'],int(r['首位'])-1)
        fixes.append(dict(r,署名=c['分件署名'],发文号=c['发文号或旧稿定位'],母稿行=int(ch[j-1]['起行'])+i-1))
    assert len(fixes)==20
    undo=ls[:]
    def record(k,b,i,j,x,y,why,url,where='正文'):
        lines=b.decode().splitlines(True);l=lines[i-1]
        assert l.startswith(x,j-1),(k,i,j,x)
        trial=l[:j-1]+y+l[j-1+len(x):];lines[i-1]=trial
        assert trial[:j-1]+x+trial[j-1+len(y):]==l
        adopt=(k==K and i in target and y==target[i])
        if adopt:
            assert trial==ls[i-1]
            undo[i-1]=l
        cases.append(dict(编号=k,分区=where,行=i,首位=j,原形=x,建议=y,处理='选入' if adopt else '不改'if y==x else '仅备读',判据=why,原行SHA256=h(l.rstrip('\n')),单处试读行SHA256=h(trial.rstrip('\n')),单处试读全文SHA256=h(''.join(lines)),回退全文SHA256=h(b),来源=url))
    for z in tab('cloud/places-173'):
        k=z['编号']
        if k not in bodies:continue
        i,j=int(z['选本行']),int(z['行内首位'])
        assert h(bodies[k].decode().splitlines()[i-1])==z['选本行SHA256']and z['记号']=='**'
        if k==K:
            x=target[i];why={43:'同站基建高潮，炮响时争吵达到顶点',145:'同站两天前相同星位接辣的，另有同署火辣辣用词',157:'遇冷哆嗦并清醒，参同站脚踝受刺激'}[i]
        elif k=='S0183':
            x={25:'不穿',37:'刺激',43:'**',49:'刺激'}[i]
            why={25:'沿361备校，衣着动词不唯一',37:'感官作用名词，参异结局27',43:'衣裙的修饰词未明，不试填',49:'痛觉和醒转，参2295脚踝例'}[i]
        else:
            x='刺激'if i>=131 else '政府'
            why='张乔两次受集体婚礼影响，同一情节但均遮' if i>=131 else '沿332机构名备校，未获同语境明字'
        record(k,bodies[k],i,j,'**',x,why,z['固定阅读位置'])
    assert len(cases)==15 and h(''.join(undo))==OLD
    nt=(v/'cloud/016/S0183/附录/002.txt').read_bytes()
    assert h(nt)=='00aabe026488c0351ab2b9c0afd9d029575fd98d543b4f9eb13f48ce4f4bf78c'
    record('S0183',nt,27,286,'**','刺激','同一角色的另一版感官说法，不并入正文','https://lgqmonline.top/thread-3037-3-1.html#pid532217251','异结局')
    assert bodies['S0600'].decode().splitlines()[102].count('官员')==4
    for i,x,y,why in [(43,'**','顶峰','程度词亦通，同署S0443有明写'),(145,'**','热辣','热辣辣可形容体感，未遇同站对应星位'),(157,'**','吹拂','103行用于海风，非直接作用于体感'),(63,'正式','正是','方向与航线相合，同音'),(107,'能就','能救','说船尚可得救，同音'),(111,'总结到','总结道','引语标志，同音'),(137,'望想','望向','回头看商船'),(197,'排了','拍了','安慰表妹的动作，保留原字')]+[(i,'林托海','林拓海','同一舰长，姓名沿336校记统一备读')for i in (7,65,81,91,115)]+[(i,'确','却','可按转折义理解，原字保留')for i in (153,187,197,201,203)]:
        c,=[c for c in ch if int(c['起行'])<=i<=int(c['止行'])]
        t=old.decode().splitlines()[i-1];assert t.count(x)==1
        record(K,old,i,t.index(x)+1,x,y,why,c['来源'])
    terms.extend(r['发文号或旧稿定位']for r in srcs)
    terms.extend(h(t)[:12]for t in parts+pieces[K])
    files=[f for f in (v/'records/audio').glob('*') if f.suffix in ('.csv','.json')]
    assert len(files)==7
    for f in files:
        s=f.read_text(encoding='utf-8-sig')
        if f.suffix=='.json':s=json.dumps(json.loads(s),ensure_ascii=False)
        assert not [z for z in terms if z in s],f.name
    return {'meeting-sources-432.csv':proofs,'meeting-parts-432.csv':spans,'meeting-readings-432.csv':cases,'meeting-correction-432.csv':fixes},toc,parts,new
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for key in ('public','private'):ap.add_argument(key,type=Path)
    ap.add_argument('--draft',type=Path);ap.add_argument('--original',type=Path);ap.add_argument('--north',type=Path);ap.add_argument('--all',action='store_true')
    args=ap.parse_args()
    tables,toc,parts,body=build(args.public,args.private,args.original,args.north)
    for file,rows in tables.items():
        assert read((ROOT/file).read_bytes())==[{k:str(v)for k,v in r.items()}for r in rows],file
        print(file,len(rows))
    if args.draft:
        f=args.draft/'02 整理正文.txt';folder=args.draft/'分章'
        assert read((args.draft/'目录.csv').read_bytes())==toc
    else:
        c=args.public/'sources/cloud';d=c/'text'/K;f=d/'manuscript.txt';folder=d/'chapters'
        assert [r for r in read((c/'chapters-432.csv').read_bytes())if r['编号']==K]==toc
        for tab in ('catalog','ready'):
            entry,=[r for r in read((c/(tab+'.csv')).read_bytes())if r['编号']==K]
            assert entry['存本SHA256']==NEW and entry['分类']=='A'
    assert f.read_bytes()==body and [f.read_bytes()for f in sorted(folder.glob('*.txt'))]==parts
    if args.all:history(args.private,body)
    print(K,'13977字，十件合并与回退通过',h(body))
