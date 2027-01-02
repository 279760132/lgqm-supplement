"""S0289-20。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-20'
BASE='5b37e78f7caf698dabb18bfcb2314e221d07ef03'
FP='2ca3b16e3b5a8c62882262b60614737ff31bce644c2fda70661b5fa1b6b12847'
M='ad0f61167e2fc9d532320b85baf14191c265f62ac73837c83ade1de91ad6eecd'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def parse(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(f):return parse(f.read_bytes())
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def total(v,b):
    t=norm(b.decode())
    idx,=v.glob('library/*总集/底稿索引.csv')
    short={t[i:i+8]for i in range(len(t)-7)}
    long={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for z in read(idx):
        if not z['文件']:continue
        raw=(idx.parent/z['文件']).read_bytes()
        assert sha(raw)==z['SHA256']
        y=norm(raw.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in long for i in range(len(y)-14)):hits.append((z['卷号'],z['原序']))
    assert sorted(hits)==[],hits
    assert n==3523
    print('历史总集',n)
def build(v,p,stage=None,all_files=False):
    def old(f):return subprocess.check_output(['git','-C',str(p),'show',BASE+':'+f])
    def rows(f):return [z for z in parse(old('sources/'+f+'.csv'))if z['编号']==K]
    jobs={z['编号']:z for z in parse(old('production/list.csv'))}
    cat={z['编号']:z for z in parse(old('sources/cloud/catalog.csv'))}
    prior={K,K+'-01',K+'-02',K+'-03',K+'-05',K+'-06',K+'-08',K+'-14',K+'-15',K+'-16',K+'-18',K+'-23',K+'-26',K+'-28',K+'-30'}
    keys=(K,'寻源','起澜','暂静','现场查访','张随便','这随便','精文组','王季明','梁逸峰','苗力摩','符有家','随大林','张美','532531006','532531305','532531712',FP[:12])
    assert {k for k,r in jobs.items()if any(x in r['作品']for x in keys)}==prior
    assert B not in jobs and B not in cat and all(z['版本指纹']!=FP[:12]for z in jobs.values())
    assert cat[K]['存本SHA256']==M and jobs[K]['可开始制作']=='待核'
    assert all(jobs[k][w]=='未见' for k in prior for w in ('已生成音频','已制成视频','已上传B站'))
    ch=rows('cloud/chapters-013');idx=rows('cloud/toc-013');nine=rows('collection-9-parts')
    parts=[z for z in nine if z['分区']=='正文'];ann=[z for z in nine if z['分区']=='附录']
    assert len(parts)==len(ch)==len(idx)==30 and len(ann)==2
    assert [z['发文号']for z in ann]==['532521281','532540363']and all(z['署名']=='这随便'for z in nine)
    assert [z['题名']for z in ch[26:]]==['坦白 下','自白 上','自白 下','总结']
    assert [z['发文号']for z in idx[27:]]==['532539049','532540011','532541316']
    assert [z['目录题名']for z in idx[27:]]==['71楼：自白 上','73楼：自白 下','76楼：总结']
    assert [z['目录题名']for z in idx[22:27]]==['57楼：惊雷','62楼：推理','63楼：抓捕','66楼：坦白 上','69楼：坦白 下']
    assert [z['发文号']for z in idx[22:27]]==['532532460','532533334','532535522','532536013','532536191']
    assert [r['目录题名']for r in idx[2:5]]==['6楼：第一天','7楼：座谈会','14楼：办公厅谈话']
    assert [r['发文号']for r in idx[2:4]]==['532523009','532524260']
    assert [r['目录题名']for r in idx[19:22]]==['49楼：寻源','52楼：起澜','53楼：暂静']
    def stamp(r):return tuple(int(x)for x in re.findall(r'\d+',r['日期']))
    assert stamp(parts[27])<stamp(parts[28])<stamp(ann[1])<stamp(parts[29])
    assert ann[1]['楼层']=='75'and ann[1]['署名']=='这随便'
    assert ann[1]['分件 SHA-256']==sha('感谢资瓷，这个案子算是完结了\n')
    sequence=[['编号','发文号','楼层','时间','分区','顺序','名称','作用','九辑分件SHA256','来源']]
    assert [x['发文号']for x in idx[15:17]]==['532528782','532529408']
    assert [x['目录行']for x in idx[15:17]]==['33','35']
    assert [x['目录题名']for x in idx[15:17]]==['37楼：闲逛 三','39楼：闲逛 四']
    assert idx[13]['目录题名']=='35楼：闲逛'and idx[13]['目录行']=='29'and idx[13]['发文号']=='532528169'
    assert idx[14]['目录题名']=='36楼：闲逛 二'and idx[14]['目录行']=='31'and idx[14]['发文号']=='532528443'
    assert [q['目录题名']for q in idx[17:22]]==['41楼：涟漪','46楼：细浪','49楼：寻源','52楼：起澜','53楼：暂静']
    assert [q['目录行']for q in idx[17:19]]==['37','39']
    assert [q['发文号']for q in idx[17:19]]==['532529747','532530505']
    assert [q['目录行']for q in idx[19:22]]==['41','43','45']
    assert [q['发文号']for q in idx[19:22]]==['532531006','532531305','532531712']
    relevant=[ann[0]]+parts[10:14]+parts[17:25]
    assert all(stamp(x)<stamp(y)for x,y in zip(relevant,relevant[1:]))
    for r,m in zip(relevant,['目录第41、43、45行','留母稿，发现小册子','留母稿，召集头人','留母稿，遇袭获救','前选，随大林苏醒','前选，探病','前选，食堂冲突','本选，王家勘查','本选，梁逸峰遇袭','本选，再探王季明','前选，陈洛登场','前选，正式列举三案','前选，另析并案理由']):
        sequence.append([K,r['发文号'],r['楼层'],r['日期'],r['分区'],r['顺序'],r['分件名'],m,r['分件 SHA-256'],r['阅读地址']])
    assert [(z['分件'],z['存本行'])for z in rows('cloud/edits-013')if z['分件']in ('20','21','22')]==[('20','1545'),('20','1547')]
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源']]
    for n,(c,q,r)in enumerate(zip(ch,idx,parts),1):
        assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
        assert c['原分件SHA256']==r['分件 SHA-256']
        pick={1:K+'-01',2:K+'-02',6:K+'-06',7:K+'-06',8:K+'-08',9:K+'-08',10:K+'-08',23:K+'-23',24:K+'-23',25:K+'-23',3:K+'-03',4:K+'-03',5:K+'-05',14:K+'-14',15:K+'-15',18:K+'-18',19:K+'-18',20:B,21:B,22:B,16:K+'-16',17:K+'-16',26:K+'-26',27:K+'-26',28:K+'-28',29:K+'-28',30:K+'-30'}.get(n,'')
        if n in [1,2,5,14,15]:
            assert sha(old('sources/cloud/text/'+pick+'/manuscript.txt'))==c['整理SHA256']
        coverage.append([K,n,c['题名'],q['发文号'],c['起行'],c['止行'],c['整理SHA256'],pick,'此前已选'if pick and pick!=B else '本批全题'if pick else '留母稿',c['来源']])
    prev=old('sources/cloud/text/S0289-06/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:51],prev[52:])]==[c['整理SHA256']for c in ch[5:7]]
    assert prev[51]==b'\n'
    prev=old('sources/cloud/text/S0289-08/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:101],prev[102:169],prev[170:])]==[c['整理SHA256']for c in ch[7:10]]
    assert prev[101]==prev[169]==b'\n'
    prev=old('sources/cloud/text/S0289-28/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:33],prev[34:])]==[c['整理SHA256']for c in ch[27:29]]and prev[33]==b'\n'
    assert sha(old('sources/cloud/text/S0289-30/manuscript.txt'))==ch[-1]['整理SHA256']
    prev=old('sources/cloud/text/S0289-23/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:127],prev[128:205],prev[206:])]==[r['整理SHA256']for r in ch[22:25]]and prev[127]==prev[205]==b'\n'
    assert sha(old('sources/cloud/text/S0289-26/manuscript.txt'))=='e9d37ad5de62a7116ba9fb6709f2ab1e7ceb1945b99cb228ad6fc71534a11eaf'
    prev=old('sources/cloud/text/S0289-03/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:37],prev[38:])]==[r['整理SHA256']for r in ch[2:4]] and prev[37]==bytes([10])
    assert [(z['分件'],z['存本行'])for z in rows('cloud/edits-013')if z['分件']=='5']==[('5','269')]
    prev=old('sources/cloud/text/S0289-16/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:123],prev[124:])]==[r['整理SHA256']for r in ch[15:17]]and prev[123]==bytes([10])
    prev=old('sources/cloud/text/S0289-18/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:83],prev[84:])]==[r['整理SHA256']for r in ch[17:19]]and prev[83]==bytes([10])
    assert [r[1]for r in coverage[1:]if not r[7]]==[11,12,13]
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章'
        toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
        assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='这随便'
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(root/'chapters-486.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a=dict(enumerate(s.splitlines(),1543))
    pieces=[(folder/f'{n:03}.txt').read_bytes()for n in (1,2,3)]
    assert raw==b''.join(pieces)and sha(raw)==FP and len(raw)==28044 and len(norm(s))==8035
    assert len(toc)==3 and len(a)==263 and len(set(q for q in a.values()if q))==132
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert len(''.join(s.split()))==9262 and not re.search(r'[*＊□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==149 and s.count('‘')==1
    assert not re.search('唱|乐队|歌|音乐|曲子|哼',s)
    fixes=[['编号','母行','楼内行','原行SHA256','加工行SHA256','加工说明','原分件SHA256','013分件SHA256','发布分件SHA256']]
    for i,(start,end)in enumerate([(1,76),(77,170),(171,263)]):
        c=ch[19+i];r=pieces[i]
        assert i==2 or r.endswith(bytes([10,10]))
        d=r if i==2 else r[:-1]
        assert sha(d)==c['整理SHA256']
        if i==0:
            q=d.decode().splitlines(True)
            for y in [2,4]:
                t=q[y]
                assert t.endswith('”'+chr(10))
                q[y]=t[:-2]+chr(10)
                fixes.append([B,y+1543,y+1,sha(q[y][:-1]),sha(t[:-1]),'沿用013段末补闭引，撤此一符可回原件',c['原分件SHA256'],sha(d),sha(r)])
            d=''.join(q).encode()
        assert sha(d)==c['原分件SHA256']
        assert list(toc[i].values())==[B,str(i+1),c['题名'],str(start),str(end),c['整理字符'],sha(r),c['来源']]
        assert len(r.splitlines())==end-start+1 and len(''.join(r.decode().split()))==int(c['整理字符'])
    repeats=[['编号','对读号','本选偏移0基','对读偏移0基','归一字数','含义','归一片段SHA256']]
    from collections import defaultdict
    text=norm(s);starts=defaultdict(list)
    for i in range(len(text)-14):starts[text[i:i+15]].append(i)
    for k in sorted(prior-{K}):
        peer=norm(old('sources/cloud/text/'+k+'/manuscript.txt').decode())
        for j in range(len(peer)-14):
            for i in starts.get(peer[j:j+15],[]):
                if i and j and text[i-1]==peer[j-1]:continue
                m=15
                while i+m<len(text)and j+m<len(peer)and text[i+m]==peer[j+m]:m+=1
                shared=text[i:i+m]
                assert shared in '看到我们的元老院精神文明工作协调小组办公室副主任专员正厅级张随便循',shared
                repeats.append([B,k,i,j,m,'张随便的职衔、姓名或紧连用字',sha(shared)])
    nxt=old('sources/cloud/text/S0289-23/manuscript.txt')
    assert sha(nxt)==cat[K+'-23']['存本SHA256']
    joined=raw+bytes([10])+nxt
    links=[['起号','止号','013起行','013止行','起题','止题','字节数','非空白字符','SHA256','说明']]
    for l,h,st,en,x,y,content,note in [(B,B,1543,1805,20,22,raw,'含1805招呼，单读止此'),(K+'-23',K+'-23',1807,2129,23,25,nxt,'承上句问话，1809点名'),(B,K+'-23',1543,2129,20,25,joined,'中间恢复1806空行，仅核拼接，不重复收稿')]:
        links.append([l,h,st,en,x,y,len(content),len(''.join(content.decode().split())),sha(content),note])
    receipts=[['项目表','SHA256','题名或人物等检索命中数']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M
        assert b''.join(mother.splitlines(True)[1542:1805])==raw
        assert len(norm(b''.join(mother.splitlines(True)[:1542]).decode()))==46556
        assert norm(mother.decode())[46556:54591]==text
        assert b''.join(mother.splitlines(True)[1542:2129])==joined
        a=dict(enumerate(mother.decode().splitlines(),1))
        assert [i for i,q in a.items()if '*'in q]==[257,929,1045,1527,1535]
        orig,=v.glob('library/*官坛九辑/分书/S0289 *')
        allparts=[]
        for n,q in enumerate(ch,1):
            path,=(orig/'分件').glob(f'{n:03} *.txt')
            x=(f/f'分章/{n:03}.txt').read_bytes()
            assert sha(x)==q['整理SHA256']and sha(path.read_bytes())==q['原分件SHA256']
            allparts.append(x)
        assert b'\n'.join(allparts)==mother
        for n,q in enumerate(ann,1):
            path,=(orig/'附录').glob(f'{n:03} *.txt')
            t=(f/f'附录/{n:03}.txt').read_bytes()
            assert t==path.read_bytes()and sha(t)==q['分件 SHA-256']
            if n==1:
                assert [t.decode().splitlines()[r]for r in range(2,61,2)]==[z['目录题名']for z in idx]
            else:assert t.decode().splitlines()==['感谢资瓷，这个案子算是完结了']
        base=v/'records/audio'
        for file in sorted(base.glob('*')):
            if file.suffix not in ('.csv','.json'):continue
            t=file.read_text(encoding='utf-8-sig')
            if file.suffix=='.json':t=json.dumps(json.loads(t),ensure_ascii=False)
            assert not any(x in t for x in keys)
            receipts.append([file.name,sha(file.read_bytes()),0])
        assert len(receipts)==8
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    marks={
        659:('婚礼','承前婚宴'),675:('愧疚','随大林回应'),685:('','引唱相关混排，仅记整行指纹'),687:('','引唱相关混排，仅记整行指纹'),689:('端着碗','后接感叹'),709:('石子','遇到孩子'),723:('黎语','交谈'),731:('草','发现物件'),739:('小册子','出现线索'),751:('目光','等待反应'),753:('两个月','后续质疑'),771:('发报员','要求增援'),809:('八位','头人聚集'),837:('白天','出示拾得物'),853:('捆在一起','扣人'),857:('马上出发','出发指令'),859:('连夜出发','接上题'),873:('敌袭','遭袭'),915:('随主任','退敌'),923:('划破','伤臂'),927:('树丛','再闻动静'),929:('**','感叹语双星保留，非人名辨认'),931:('倪琼布','回话解误'),937:('先遣队','援兵抵达'),943:('俘虏','带回消息'),949:('先撤','分头行动，非已完成抓人'),951:('睁开眼','转已选第14题'),953:('四天四夜','明确昏迷时长'),959:('听进去了','回应上题交谈'),
        1357:('王季明','第18题获知病人姓名'),1413:('护理王老师','初托付'),1541:('强烈的感觉','第19题结束食堂冲突后谈话'),
        1543:('王季明的家','第20题改在教师家勘查'),1545:('调查记录','门窗及钥匙，013闭引'),1547:('打斗痕迹','现场情况，013闭引'),1551:('金质奖杯','奖杯线索'),1575:('空了','缺位'),1579:('卧室','勘查卧室'),1587:('教师宿舍','转场'),1597:('家里人','核发现者'),1599:('有家老师','向兄弟中另一人问话'),1611:('别过','告辞'),1617:('首长','呼声引出下一题'),1619:('循着声音','回应上题'),1631:('梁逸峰','招待'),1661:('陈洛','先提到陈洛'),1679:('送送','出门相送'),1691:('小心','遇袭'),1693:('梁逸峰','伤者明确'),1695:('堵截','追缉'),1697:('急救','现场施救'),1699:('医院','已到医院'),1701:('自裁','袭击者下场'),1709:('救回来了','暂时获救'),1711:('沉默','梁遇袭场面收束'),
        1713:('佛山铁厂','转读内参'),1749:('内参','确认所读'),1751:('案子','转问案情'),1753:('两位受害人','教师与新来公务员两案'),1765:('铁厂','两人来历'),1769:('正在寻找','失踪者待查'),1771:('去看看王老师','再访起意'),1779:('病房','再次来医院'),1781:('张美','仍由张美照护王老师'),1793:('静养','安抚病人'),1795:('告一段落','退出病房'),1797:('小美','叫住张美'),1801:('困难','安慰护士'),1803:('挺直','结束交谈'),1805:('熟悉的声音','新对话尚未点名，留题尾'),1807:('体检','已选下一题问话'),1809:('陈洛','已选第23题才点明来人'),1939:('第一起','三案其一，王季明'),1941:('第二起','三案其二，梁逸峰'),1943:('第三起','三案其三，陈洛'),2017:('三起案件','并案理由另论')}
    for i in sorted(set(range(1543,1806,2))|set(marks)):
        if i not in a:continue
        line=a[i]
        key,why=marks.get(i,('','原段照录'))
        assert key in line,(i,key)
        j=line.index(key)+1
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-1542 if 1543<=i<=1805 else '',j,why,sha(line),q['来源']])
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,x,y,reason in [
        (1551,'知识','指示','顺着方向看奖杯，疑同音'),
        (1651,'随口应到','随口应道','引语后应答'),
        (1711,'轻声，回应','轻声回应','谓语和修饰语相连'),
        (1753,'拿到许可苗力摩','拿到许可，苗力摩','前后主语不同，宜停顿'),
        (1767,'大规模机会','大规模集会','与散发相对，用词未确，原字保留'),
        (1769,'铁厂的个人','铁厂的工人','上问身份，同段另说铁厂，个人亦能作人解，不径改'),
        (1771,'抓活的的话','抓活的的话','前的指人，后接的话，勿删'),
        (1793,'护理地','护理得','后接程度补语'),
        (1805,'熟悉的声音','熟悉的声音','招呼引出后题，不补说话人')]:
        n=int(i>=1619)+int(i>=1713);r=i-[1543,1619,1713][n]
        j=a[i].index(x)+1
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'revisit-links':links,'revisit-fixes':fixes,'revisit-repeats':repeats,'revisit-events':sequence,'revisit-lines':lines,'revisit-readings':trials,'revisit-coverage':coverage}
    if str(v)!='-':out.update({'revisit-receipts':receipts})
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-486.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='revisit-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
