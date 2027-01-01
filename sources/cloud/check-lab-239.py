"""2640 复核。参数为私存根目录、补遗根目录。可加 --snap 回放文件及 --original 原书库。"""
import argparse,csv,hashlib,io,json,re,subprocess,unicodedata
from pathlib import Path

if not __debug__:raise SystemExit('请启用断言')
HERE=Path(__file__).resolve().parent
BASE='66e49a03ef60f79e9f92440189e12d0d8c84ba43'
K='2640'
DIGEST='4e7b61800858cca5dfe8d4af6fb764f8d82aff7ddc90765764e4e5401c20d8fb'
TITLE='白大褂的往事'
AUTHOR='电子之灵'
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
    names={K:['白大褂的往事','白大褂往事','实验室安全纪律','5488750738','4e7b61800858','典林','黄秋寒']}
    for name,table in sorted(tables.items()):
        seq=[(r.get('编号',r.get('卷号','其他')),norm(str(r)))for r in table]
        for k,keys in names.items():
            auth=cat[k]['署名']
            hits=[j for j,t in seq if any(w in t for w in keys)]
            by=[j for j,t in seq if auth in t and not any(w in t for w in keys)]
            assert hits==([K]if name in ['制作总表','历史总目','云端目录']else[])and not by
            audit.append([k,name,len(table),'、'.join(hits)or'无',len(by),'按题名、关键词、作者、人物、帖号及指纹'])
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
    c=p/'sources/cloud'
    cat={r['编号']:r for r in parse(historical(p,'sources/cloud/catalog.csv'))}
    jobs={r['编号']:r for r in parse(historical(p,'production/list.csv'))}
    assert cat[K]['署名']==AUTHOR and cat[K]['作品']==TITLE and cat[K]['分类']=='B'
    assert [jobs[K][x]for x in ['可开始制作','已生成音频','已制成视频','已上传B站']]==['待核','未见','未见','未见']
    idx=one(v.glob('library/*总集/底稿索引.csv'));inv=read(idx)
    full=(idx.parent/one(t for t in inv if t['卷号']==K)['文件']).read_bytes()
    assert full==one(v.glob('library/*编校/*/2640 */02 正文.txt')).read_bytes()
    assert h(full)==cat[K]['存本SHA256']==DIGEST
    ls=full.splitlines(True)
    assert len(ls)==135
    a={i:part.decode().rstrip('\n')for i,part in enumerate(ls,1)if i!=41}
    assert a[1].endswith('一楼百度。')and '吧友'in a[1]and '进度'in a[1]
    assert a[7].startswith('?叒叕')and a[9][11:15]=='实验事故'and a[45][74:76]=='又是'
    assert a[9][18:20]=='夺去'and a[9][23]=='条'and a[9][31:33]=='姓名' and a[9][42:44]=='重伤'and a[9][60:63]=='抚恤金'
    assert a[9][90:92]==a[77][191:193]=='生命'
    assert a[99][158:164]=='捡回了一条命'
    assert a[93][7:9]=='造出'and a[93][19:21]=='早出'and a[93][14:19]=='我们却还没'
    assert a[27].endswith('典林走上了台。')and a[29][0]=='“' and a[31].endswith('明白没有？“')
    assert len(a[31])==106 and a[33]=='“明白！”'and a[35].startswith('听着整齐划一的回答')
    assert a[37]==a[39] and [a[j].count('*')for j in (85,87,89)]==[2,2,5]
    assert a[131][11:16]=='加入了海军' and a[131][19:24]=='随船工程师'and a[133][50:52]=='往事'and a[135][6:11]=='超级电容组'
    old=[40,45,47,49,51,55,57,59,61,63,70,72,74,76,78,80,82,84,86,88,90,94,96,98,100,104,106,108,110,114,116,118,120,122,124,126,128,130,134,136,138,140,144,146,148,150,152,154,156,160,164,166,168,170,174,176,178,180,182,186,188,190,192,194,196,198,202,204]
    page=[459,464,465,466,467,469,470,471,472,473,476,478,479,480,481,482,483,484,485,486,487,489,490,491,492,494,495,496,497,499,500,501,502,503,504,505,506,507,509,510,511,512,514,515,516,517,518,519,520,522,524,525,526,527,529,530,531,532,533,535,536,537,538,539,540,541,543,544]
    assert len(old)==len(page)==68
    if snap:
        from lxml import html
        data=snap.read_bytes();assert h(data)=='da34ddc089e8c75445ac8c12dd0ac0dfa86b0e1129c58915036b3fb4d01956ec'
        nodes={e.sourceline:e for e in html.fromstring(data.decode()).xpath('//*[@id="mw-content-text"]//p')}
        assert nodes[459].xpath('ancestor::blockquote')and not nodes[464].xpath('ancestor::blockquote')
        assert nodes[466].text.startswith('?叒叕')and not list(nodes[466])
    if original:
        book=['']+subprocess.check_output(['git','-C',str(original),'show',WIKI+':data/wikitext/'+TITLE+'.txt']).decode().splitlines()
        assert '5488750738'in book[11]and '完结'in book[26]and book[37]=='<blockquote>'and book[42]=='</blockquote>'
    rows=[['编号','存稿行','旧页行','回放HTML行','定位','非空白字符','原行SHA256','校核']]
    notes={1:'作者说明，独立引文框',3:'声响起叙',7:'第1位问号，未获明字',9:'第32至33位同音试校，见同段第91至92位',27:'发言人登台',29:'讲话开引',31:'第106位试校闭引',33:'另行应答',35:'应答后叙述',37:'第一声应答',39:'第二声应答',43:'恢复叙事',45:'第75至76位复见重复语义',77:'第192至193位生命',93:'第20位早，参同句第8位造，试校',99:'第159至164位捡回一条命的叙述',131:'任职',133:'回扣篇名',135:'设备完成充电'}
    for j,(n,w)in enumerate(zip(old,page)):
        i=2*j+1
        if i==41:
            rows.append([K,i,n,w,'原位','','','引唱，仅定位']);continue
        t=a[i]
        if original:assert t==book[n]
        if snap:assert t==nodes[w].text_content().strip()
        rows.append([K,i,n,w,'说明'if i==1 else '前段'if i<41 else '后段',len(''.join(t.split())),h(t),notes.get(i,'照存')])
    parts=[['编号','范围','性质','非空白字符','字节数','范围SHA256','开引','闭引']]
    def add(start,end,note,data):
        text=data.decode()
        parts.append([K,f'{start}至{end}',note,len(''.join(text.split())),len(data),h(data),text.count('“'),text.count('”')])
    pre=b''.join(ls[2:40]);post=b''.join(ls[42:]);intro=b''.join(ls[:2])
    add(1,2,'作者说明原位',intro);add(3,40,'前段原字',pre);add(43,135,'后段原字',post)
    assert a[97]==a[107]=='……'
    for i,j,title in [(43,76,'第一场后部分'),(77,98,'第二场'),(99,108,'第三场'),(109,132,'第四场'),(133,135,'第五场')]:
        add(i,j,title+'原字',b''.join(ls[i-1:j]))
    assert pre.count(a[31].encode())==1
    trial=pre.replace(a[31].encode(),(a[31][:-1]+'”').encode())
    add(3,40,'仅校31行末闭引试排',trial)
    assert pre.count(a[9].encode())==1
    alt=pre.replace(a[9].encode(),(a[9][:31]+'性命'+a[9][33:]).encode())
    add(3,40,'仅校9行同音二字试排',alt)
    second=b''.join(ls[76:98])
    assert second.count(a[93].encode())==1
    third=second.replace(a[93].encode(),(a[93][:19]+'造'+a[93][20:]).encode())
    add(77,98,'仅校93行第20位试排',third)
    assert [n.decode().count(ch)for n in (pre+post,trial+post)for ch in '“”']==[41,39,40,40]
    stack=0
    for mark in re.findall('[“”]',(trial+post).decode()):
        stack+=1 if mark=='“'else -1
        assert stack in (0,1)
    assert stack==0
    audit=project(v,p,cat,jobs,None)
    reply=norm(a[37]+a[39]);assert len(reply)==18
    for k,i in [('2026','15'),('2026','53'),('2182','1')]:
        r=one(x for x in inv if x['卷号']==k and x['原序']==i)
        b=(idx.parent/r['文件']).read_bytes();assert h(b)==r['SHA256']
        t=norm(b.decode());pos=t.index(reply)+1
        u=longest(norm(pre.decode()),t);z=longest(norm(post.decode()),t)
        assert u==18 and z<=5
        audit.append([K,k+'原序'+i,1,'应答','','归一第'+str(pos)+'位，前后段各自最长连续同文'+str(u)+'、'+str(z)+'字'])
    result=[('lab-positions',rows),('lab-parts',parts),('lab-project',audit)]
    if original:
        anchors={'第7行起句':a[7][1:10],'第7行中段':'科技树越爬越高','题名':TITLE,'入口':'5488750738'}
        found=scan(original,anchors)
        result.append(('lab-history',[['位置','检索片段SHA256','Git对象','行号','行SHA256']]+found))
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('private','public','--original','--snap'):ap.add_argument(k,type=Path)
    args=ap.parse_args()
    for name,rows in verify(args.private,args.public,args.original,args.snap):
        with (HERE/(name+'-239.csv')).open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows]
    print('2640 原指纹与68个位置核合，41行仅定位，试排未写入正文。回放复验',bool(args.snap),'旧库复验',bool(args.original))
