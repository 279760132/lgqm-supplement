"""核2846三处候校，不生成原文或替换稿。参数：公库根 私库根 [--original 原始书库根]。"""
from pathlib import Path
import argparse,csv,hashlib,io,json,re,subprocess
if not __debug__:raise SystemExit('核验须启用断言')
BASE='884d40eaf6d905b4cfa556323007c1c2d334f225'
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
K='2846'
OLD='cf3fbda194a8577ada1158575bd2dc78e0df8d8835a15ad1d5b928c46ea68122'
QUOTED='9a0cf8e55d1f597f05950ba3ed987129238dc95207b3151ce1073103db63ab1b'
ROOT=Path(__file__).resolve().parent
def h(b):
    return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def get(p,rev,name):
    return subprocess.check_output(['git','-C',str(p),'show',rev+':'+name])
def read(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def build(p,v,w=None):
    def tab(f):return read(get(p,BASE,'sources/'+f+'.csv'))
    def sub(f):return [z for z in tab(f)if z['编号']==K]
    jobs={z['编号']:z for z in read(get(p,BASE,'production/list.csv'))}
    cat,=sub('cloud/catalog')
    assert cat['存本SHA256']==OLD and cat['分类']=='B'and cat['署名']=='波尔布特'
    assert jobs[K]['版本指纹']==OLD[:12]and jobs[K]['可开始制作']=='待核'
    assert all(jobs[K][s]=='未见'for s in ('已生成音频','已制成视频','已上传B站'))
    terms=['阿贵正传','阿貴正傳','阿Ｑ正传','阿Q正传','未庄大劫案','绍兴府三大案','阿贵被抓','阿贵的发迹','阿贵的返贫','未庄粮税']
    assert {k for k,r in jobs.items() if any(a in r['作品']for a in terms)}=={K}
    assert jobs['S0275']['作品']=='林阿贵的幸福生活'and not jobs['S0275']['版本指纹']
    folder,=(v/'library').glob('*/分书/2846 *')
    manuscript=(folder/'02 校读正文.txt').read_bytes()
    a=manuscript.decode().splitlines(True)
    assert h(manuscript)==OLD and len(a)==623 and len(''.join(manuscript.decode().split()))==20097
    assert [i for i,x in enumerate(a,1)if '*'in x]==[313,543,565]
    raw=(folder/'对照/原楼整理稿.txt').read_text().splitlines(True)
    assert [i for i,(x,y)in enumerate(zip(a,raw),1)if x!=y]==[63] and len(raw)==len(a)
    assert raw[62].replace('**','火辣')==a[62]
    if w:assert get(w,WIKI,'data/wikitext/阿贵正传.txt').decode().splitlines()[95]==a[62].rstrip('\n')
    orig=sub('forum-chapters');parts=sub('cloud/chapters-002')
    assert [r['章节号或发文号']for r in orig]==['532225720','532225722','532225724','532225725','532225726']
    assert [r['发文号']for r in parts]==[r['章节号或发文号']for r in orig]
    q=a.copy();quotes=sub('cloud/quotes-002')
    assert len(quotes)==6
    for r in quotes:
        i,j=int(r['合稿行'])-1,int(r['字符位'])-1
        assert q[i][j]==r['原符号']and h(q[i])==r['校前行SHA256']
        q[i]=q[i][:j]+r['校后符号']+q[i][j+1:]
        assert h(q[i])==r['校后行SHA256']
    assert h(''.join(q))==QUOTED
    pieces=sorted((folder/'分件').glob('*.txt'))
    assert len(orig)==len(parts)==len(pieces)==5
    spans=[];evidence=[];trials=[]
    for i,(o,r,f) in enumerate(zip(orig,parts,pieces),1):
        x,y=int(r['合稿首行']),int(r['合稿末行'])
        b=f.read_bytes()
        assert h(b)==o['校读分件 SHA-256']and b.decode()==''.join(a[x-1:y])
        assert h(''.join(q[x-1:y]))==r['校后分章SHA256']
        assert r['来源']==o['阅读地址']and r['章序']==str(i)and o['署名']=='波尔布特'
        spans.append(dict(编号=K,章序=i,章节=r['原题'],发文号=r['发文号'],时刻=o['页面时间'],合稿首行=x,合稿末行=y,非空白字符=r['非空白字符'],分件SHA256=h(b),引号校后SHA256=r['校后分章SHA256'],来源=r['来源']))
    assert b'\n'.join(f.read_bytes()for f in pieces)==manuscript
    def point(k,part,b,n,s,why,url):
        line=b.decode().splitlines()[n-1]
        j=line.index(s)+1 if s else ''
        evidence.append(dict(编号=k,件或发文号=part,行=n,首位=j,核词或标记=s,核查事项=why,行SHA256=h(line),所在稿SHA256=h(b),来源=url))
    def loc(n):
        r,=[z for z in spans if z['合稿首行']<=n<=z['合稿末行']]
        return r
    for n,s,why in [
        (127,'','前导叙述'),(129,'','引唱仅定位，保留前后剧情，不作转写'),
        (255,'','赌局场景'),(257,'','场中呼声起'),(261,'','场中应答'),(265,'','赌局输赢叙述，非据歌字认作独立作品'),
        (491,'','叙述并未开唱'),(493,'','后接引语仅定位'),(495,'','后接情节仅定位'),
        (161,'私通','人物原有成见'),(309,'姘头','人物将两名尼姑与和尚相连'),(311,'杀人','将劫持解作灭口'),(313,'**','关系名词，属人物猜测'),(315,'大师','求饶'),(317,'大师','对方反问，未坐实猜测'),
        (531,'税务局','县级任职'),(533,'县里','县级决定'),(543,'**','县级机构及货郎兼细作'),(545,'货郎','阿贵未被发展为细作'),(547,'县城','派人打探'),(551,'兼','两个带引号身份间同篇用兼'),(565,'**','小丁的两个身份'),(587,'暗探','回证暗探身份'),(611,'山阴县','破案'),(621,'补偿','处置后果'),(623,'再来','反问收束')]:
        z=loc(n);point(K,z['发文号'],manuscript,n,s,why,z['来源'])
    assert '没有唱' in a[490] and '”兼“'in a[550]
    idx,=v.glob('library/*总集/底稿索引.csv')
    old=read(idx.read_bytes())
    for num,lineno,webline,s,why in [
        ('0090',21,28,'奸情','跟某人的关系，害怕败露'),('0090',23,30,'私通','同处指行为'),
        ('0133',49,62,'私情','有私情为关系叙述'),('0133',49,62,'奸情','同一行关联人命改用奸情'),('0133',51,64,'私通','传闻复述'),('0133',55,68,'奸情','疑因关系杀人'),('0133',65,78,'奸情','对传闻提出反问'),
        ('0094',45,56,'通过县政府','同一介词搭配'),('0094',53,64,'县政府','办公机构'),
        ('0010',35,48,'兼职政保总局的密探','密探兼任'),('0041',3,10,'兼职','两组引号间，前有还'),('0106',5,18,'兼职当盗匪','从商兼具另一身份')]:
        r,=[x for x in old if x['卷号']=='1001'and x['文件'].split('/')[-1].startswith(num+' ')and '/正文/'in x['文件'] and x['分类']=='正文']
        assert r['作者']=='波尔布特'
        b=(idx.parent/r['文件']).read_bytes()
        assert h(b)==r['SHA256']
        url=r['来源'];rev,path=url.split('/blob/')[1].split('/',1)
        dest=p if '/279760132/'in url else w
        if dest:assert get(dest,rev,path).decode().splitlines()[webline-1]==b.decode().splitlines()[lineno-1]
        point('1001',num,b,lineno,s,why,url+'#L'+str(webline))
    more=tab('continued-parts')
    def further(k,kind,no):
        r,=[z for z in more if z['编号']==k and z['分区']==kind and z['顺序']==str(no)]
        f,=(v/'library').glob('*/分书/'+k+' */'+('分件'if kind=='正文'else '附录')+f'/{no:03} *.txt')
        b=f.read_bytes()
        assert h(b)==r['整理后 SHA256']
        if k=='S0194':assert r['署名']=='波尔布特'
        return r,b
    for kind,no,i,s,why in [('卷首',1,1,'穿越科普馆','作者自报首发平台，追查路径'),('卷首',1,3,'2015','首节与草稿'),('卷首',1,5,'2019','作者说明写完，相关草稿未入本篇'),('原注',3,1,'阿贵正传','山阴县长设定回指本篇'),('原注',5,1,'阿贵正传','第十节另有原作回指'),('正文',7,7,'县政府内','机构内部'),('正文',7,13,'兼职干部','同署政保局干部另有兼任'),('正文',8,59,'丑事','异读反例，遮掩行为但未用奸情'),('正文',9,97,'兼职','政保局兼职')]:
        r,b=further('S0194',kind,no)
        point('S0194',r['发文号'],b,i,s,why,r['原帖位置'])
    r,b=further('2295','正文',6)
    rec,=v.glob('library/*/大图书馆五处拟校.csv')
    assert h(rec.read_bytes())=='fda771a85113b3d8c62d440b822876d48d6d21f5c645cd5d71ce4f495e196607'
    rr,=[z for z in read(rec.read_bytes())if z['章序']=='6']
    assert rr['论坛楼层']==r['原帖位置']and r['发文号']=='532229900'
    assert [rr[z]for z in ['原符号','对照字','本楼去空白后字位']]==['**','兼职','2505']
    assert len(''.join(b.decode().split('兼职')[0].split()))==2504
    if w:assert get(w,WIKI,'data/wikitext/大图书馆袭击事件.txt').decode().splitlines()[615]==b.decode().splitlines()[78]
    point('2295',r['发文号'],b,79,'兼职','同站次月异作双星按表校读，有旧稿明字。非本篇异本',r['原帖位置'])
    for i,word,alt,why in [(313,'奸情','私情、丑事、勾当','同段私通猜疑引出恐遭灭口，同署另作败露与命案语例'),(543,'政府','衙门、官府、警局','县级行政及征税语境，同署另作相同介词结构'),(565,'兼职','兼任、兼作、也是','两身份间对举，本篇有单字兼，同署密探例与同期遮字例')]:
        j=a[i-1].index('**')
        assert a[i-1]==q[i-1] and a[i-1].count('**')==1
        line=a[i-1];test=line[:j]+word+line[j+2:]
        r=loc(i)
        row=dict(编号=K,发文号=r['发文号'],合稿行=i,分件行=i-r['合稿首行']+1,首位=j+1,原标='**',候校=word,异读举例=alt,结论='仅编辑推校，不写入底稿',依据=why,原行SHA256=h(line),试校行SHA256=h(test))
        for name,lines,digest in [('原稿',a,OLD),('校引号稿',q,QUOTED)]:
            temp=lines.copy();temp[i-1]=test
            row[name+'单改SHA256']=h(''.join(temp))
            temp[i-1]=test[:j]+'**'+test[j+2:]
            assert h(''.join(temp))==digest
            row[name+'回退SHA256']=digest
        trials.append(row)
    files=[f for f in (v/'records/audio').glob('*')if f.suffix in ('.csv','.json')]
    assert len(files)==7
    for f in files:
        t=f.read_text(encoding='utf-8-sig')
        if f.suffix=='.json':t=json.dumps(json.loads(t),ensure_ascii=False)
        assert not any(x in t for x in terms+[OLD[:12],QUOTED[:12]]+[z['发文号']for z in spans])
        if f.name=='逐集视频.csv':
            hits=[(z['卷号'],z['分P'],k)for z in read(f.read_bytes())for k,value in z.items()if K in value]
            assert hits==[('1011','22','CID'),('2011','6','CID'),('2012','19','CID'),('2017','33','CID')]
    return {'agui-parts-439.csv':spans,'agui-evidence-439.csv':evidence,'agui-trials-439.csv':trials}
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for key in ('public','private'):ap.add_argument(key,type=Path)
    ap.add_argument('--original',type=Path)
    args=ap.parse_args()
    for file,rows in build(args.public,args.private,args.original).items():
        assert read((ROOT/file).read_bytes())==[{k:str(v)for k,v in r.items()}for r in rows],file
        print(file,len(rows))
    print('2846 五节、六处旧引号与三处可逆候校核合，原稿不变')
