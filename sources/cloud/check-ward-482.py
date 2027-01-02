"""S0289-18。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-18'
BASE='ccda775609e1224d7f2ea532d3c98d8df00ab792'
FP='4e45abf68255ae5308faec6c20bd795825c04f0130a8d3b5afbf04afc44fa15b'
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
    prior={K,K+'-01',K+'-02',K+'-03',K+'-05',K+'-06',K+'-08',K+'-14',K+'-15',K+'-16',K+'-23',K+'-26',K+'-28',K+'-30'}
    keys=(K,'医院探视','涟漪','细浪','张随便','精文组','王季明','时袅仁','冯译漫','苗力摩','这随便','张美','张琪','探病','任天堂案','艾贝贝','532529747','532530505',FP[:12])
    assert {k for k,r in jobs.items()if any(x in r['作品']for x in keys)}==prior|{'2470','2017','N0074'}
    assert jobs['2017']['作品']=='南海的涟漪'and jobs['2018']['作品']=='青澳往事'
    assert all(jobs[k]['已生成音频']=='是'for k in ('2017','2018','N0074'))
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
    relevant=[ann[0]]+parts[16:25]
    assert all(stamp(x)<stamp(y)for x,y in zip(relevant,relevant[1:]))
    for r,m in zip(relevant,['目录第37和39行','前选，离街时相遇','本选，获报到探视','本选，转访及食堂冲突','王家勘查，留母号','梁逸峰遇袭，留母号','再探王季明，留母号','前选，陈洛登场','前选，正式列举三案','前选，另析并案理由']):
        sequence.append([K,r['发文号'],r['楼层'],r['日期'],r['分区'],r['顺序'],r['分件名'],m,r['分件 SHA-256'],r['阅读地址']])
    assert not any(z['分件']in ('18','19')for z in rows('cloud/edits-013'))
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源']]
    for n,(c,q,r)in enumerate(zip(ch,idx,parts),1):
        assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
        assert c['原分件SHA256']==r['分件 SHA-256']
        pick={1:K+'-01',2:K+'-02',6:K+'-06',7:K+'-06',8:K+'-08',9:K+'-08',10:K+'-08',23:K+'-23',24:K+'-23',25:K+'-23',3:K+'-03',4:K+'-03',5:K+'-05',14:K+'-14',15:K+'-15',18:B,19:B,16:K+'-16',17:K+'-16',26:K+'-26',27:K+'-26',28:K+'-28',29:K+'-28',30:K+'-30'}.get(n,'')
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
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章'
        toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
        assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='这随便'
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(root/'chapters-482.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a=dict(enumerate(s.splitlines(),1341))
    pieces=[(folder/f'{n:03}.txt').read_bytes()for n in (1,2)]
    assert raw==b''.join(pieces)and sha(raw)==FP and len(raw)==19493 and len(norm(s))==5460
    assert len(toc)==2 and len(a)==201 and len(set(q for q in a.values()if q))==100
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert a[1465]==a[1483]=='“啊？”'
    assert len(''.join(s.split()))==6438 and not re.search(r'[＊□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==125 and s.count('‘')==4 and s.count('*')==6
    assert not re.search('唱|乐队|歌|音乐|曲子|哼',s)
    assert pieces[0].endswith(bytes([10,10]))
    for i,(start,end)in enumerate([(1,84),(85,201)]):
        c=ch[17+i];r=pieces[i]
        assert sha(r if i else r[:-1])==c['原分件SHA256']==c['整理SHA256']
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
                assert shared in '看到我们的元老院精神文明工作协调小组办公室副主任专员正厅级张随便走进'
                repeats.append([B,k,i,j,m,'张随便的职衔、姓名或紧连用字',sha(shared)])
    def longest(y):
        lo,hi=0,15
        def match(n):
            a={}
            for i in range(len(text)-n+1):a.setdefault(text[i:i+n],i)
            for j in range(len(y)-n+1):
                if y[j:j+n]in a:return a[y[j:j+n]],j
        assert match(hi)is None
        while lo+1<hi:
            m=(lo+hi)//2
            if match(m):lo=m
            else:hi=m
        return [*match(lo),lo]
    peers=[['选本','对照号','书名','署名','原序或范围','章节','制作状态','对读SHA256','本选归一偏移','对读归一偏移','最长连续字数','来源']]
    for k in ['2470','N0074']:
        c=cat[k]
        d=old('sources/cloud/text/'+k+'/manuscript.txt')
        assert sha(d)==c['存本SHA256']
        peers.append([B,k,c['作品'],c['署名'],c['选用范围'],'全选本',jobs[k]['已生成音频'],sha(d),*longest(norm(d.decode())),c['来源']])
    receipts=[['项目表','SHA256','含涟漪记录数','归属卷号','说明']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M
        assert b''.join(mother.splitlines(True)[1340:1541])==raw
        assert len(norm(b''.join(mother.splitlines(True)[:1340]).decode()))==41096
        assert norm(mother.decode())[41096:46556]==text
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
            matches=[q for q in read(file)if '涟漪'in str(q)]if file.suffix=='.csv'else[]
            assert all(w not in t for w in keys if w!='涟漪')
            v2017=[z for z in matches if z.get('卷号')=='2017'];v2018=[z for z in matches if z.get('卷号')=='2018']
            assert len(matches)==len(v2017)+len(v2018)
            assert all(q['书目']==jobs[q['卷号']]['作品']for q in matches)
            if file.name=='公开稿件.csv':
                assert len(v2017)==1 and v2017[0]['分P数']=='52'
                for k,num in [('2017','52'),('2018','51')]:
                    q,=[r for r in read(file) if r['卷号']==k]
                    assert q['BV']==jobs[k]['BV']and q['分P数']==num
            elif file.name=='逐集视频.csv':
                assert len(v2017)==52 and len(v2018)==1 and v2018[0]['分P']=='38'
                for k,num in [('2017',52),('2018',51)]:
                    assert sorted(int(q['分P'])for q in read(file)if q['卷号']==k and q['BV']==jobs[k]['BV'])==list(range(1,num+1))
            elif file.name=='底稿对照.csv':
                assert len(v2017)==67 and len(v2018)==1 and v2018[0]['原序']=='38'
                assert v2018[0]['标题']=='第三十八章 涟漪'
            elif file.name=='全书总表.csv':assert len(v2017)==1 and len(matches)==1
            else:assert not matches and '涟漪'not in t
            receipts.append([file.name,sha(file.read_bytes()),len(matches),'、'.join(sorted(set(q['卷号']for q in matches))),'同题异作'if matches else'未命中'])
        assert len(receipts)==8
        ix,=v.glob('library/*总集/底稿索引.csv')
        for k,num in [('2018',59),('2017',64)]:
            cc=[r for r in read(ix)if r['卷号']==k and r['文件']]
            assert len(cc)==num
            for q in cc:
                bb=(ix.parent/q['文件']).read_bytes()
                assert sha(bb)==q['SHA256']and q['作品']==jobs[k]['作品']
                if k=='2018'and q['原序']=='38':
                    assert q['篇名']=='第三十八章 涟漪'and q['作者']=='姜淑影'
                    assert sha(bb)=='63e7aee06d2a074922f1b297447ad3909feb04061af9e0ae3125cd50eec89f40'
                peers.append([B,k,q['作品'],q['作者'],q['原序'],q['篇名'],jobs[k]['制作范围']+'（全书）',sha(bb),*longest(norm(bb.decode('utf-8-sig'))),q['来源']])
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    marks={
        1337:('关系','此前离街时对话'),1339:('没有','上篇未能挽留'),
        1341:('一大早','另日起获报'),1343:('昨晚','回顾上一题'),1347:('抢劫杀人案','最初传闻，后文病人仍在世'),1355:('数学','辨别老师身份'),1357:('王季明','病人实名'),1359:('邻居','房门异常，入内见人倒地'),1361:('去看看','动机'),1363:('任天堂','书为线索'),1371:('不能确定','线索不等于定案'),1373:('现在就去医院','三人出发'),1383:('百仞城总医院','到院'),1385:('中风','就医情况'),1391:('生命尚在','确认仍活着'),1395:('生活秘书','张美从业经历，现任护士'),1399:('张子怡','护士主管'),1409:('纪箨雒','张美前任姓名'),1413:('护理王老师','交托照护'),1419:('张美','解释病人需求'),1423:('弄好','三人帮忙'),
        1425:('休息室','同院转场'),1427:('艾贝贝','病理科主任'),1431:('SB','原字母照读，不展开'),1435:('高级病房','带去另一病区'),1439:('冯译漫','床上另一人'),1445:('昨天','昨日另有交通意外'),1447:('没拉住','回指1339'),1449:('擦到','本人解释'),1453:('出院','观察后可出院'),1455:('花费','愿承担费用'),1463:('怪特别','话未尽'),1465:('啊','冯译漫回应'),1467:('好看','接前话'),1477:('张琪','邀吃午饭'),1479:('走了','告别冯译漫'),1481:('偷听','转向张琪'),1483:('啊','张琪回应，与1465非重复段'),1487:('护士长','张琪答辩'),1491:('骨头','病人身份未确，不推断与前文店主相同'),1495:('食堂','四人吃饭'),1501:('寄生虫','对话提及动物'),1507:('猫','随大林回应'),1509:('小动物','受击前一句'),
        1511:('砸到','张随便头部受击，身后一女子离开'),1513:('苗力摩','追赶'),1515:('压在','追上'),1517:('制服','合力制服'),1519:('盘子','时袅仁说明已控制及所用物件'),1521:('医药费','要求医院承担'),1523:('那是','时袅仁回应'),1525:('怎么管','问医院管理'),1527:('***','前雇主称谓。后文那元老回指同段，不据此补名'),1529:('法律','追问处置'),1531:('限制行为能力人','时袅仁提出能力限制'),1533:('监护人','反问责任，未点明监护人'),1535:('***','亲密关系所指，不能由前词确认姓名或认定两处同人'),1537:('照章办事','不作裁定，交对方照章办事并告知结果'),1539:('出去了','时袅仁离开'),1541:('强烈的感觉','个人推断，非诊断或侦查结果'),
        1543:('王季明的家','第20题另转现场'),1617:('首长','呼声引出下一题'),1619:('循着声音','回应上题'),1691:('小心','遇袭'),1709:('救回来了','暂时获救'),1753:('两位受害人','教师与新来公务员两案'),1769:('正在寻找','失踪者待查'),1779:('病房','再次来医院'),1781:('张美','仍由张美照护王老师'),1795:('告一段落','再访告一段落'),1803:('挺直','呼应张美处境'),1805:('熟悉的声音','新对话尚未点名'),1809:('陈洛','已选第23题才点名'),1939:('第一起','三案其一，王季明'),1941:('第二起','三案其二，梁逸峰'),1943:('第三起','三案其三，陈洛'),2017:('三起案件','并案理由另论')}
    assert a[1527][21:24]==a[1535][27:30]=='***'
    assert '元老的生活秘书'in a[1527] and '那元老'in a[1527]and '枕边人'in a[1535]
    assert '照章办事'in a[1537]and '有结果'in a[1537]
    if str(v)!='-':
        assert [k for k,q in a.items()if '***'in q]==[1045,1527,1535]
        assert all('张随便'not in a[i]for i in [1939,1943])
    for i in sorted(set(range(1341,1542,2))|set(marks)):
        if i not in a:continue
        line=a[i]
        key,why=marks.get(i,('','原段照录'))
        assert key in line,(i,key)
        j=line.index(key)+1
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-1340 if 1341<=i<=1541 else '',j,why,sha(line),q['来源']])
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,x,y,reason in [
        (1345,'摸一下脸','抹一下脸','毛巾洗漱动作，摸也可读'),
        (1345,'回复了常态','恢复了常态','醒后复原，原词也能成立'),
        (1373,'说吧，随手','说罢，随手','话后接出发动作'),
        (1377,'感叹到','感叹道','发言后提示语'),
        (1377,'多事破产','多是破产','介绍教徒出身'),
        (1381,'努力把','努力吧','语气词'),
        (1391,'望着着','望着','疑重复助词'),
        (1431,'SB','SB','原样读两个字母，不替换'),
        (1433,'什么什么事','什么什么事','口头重复，未删'),
        (1435,'走出了们','走出了门','带人去另一病房'),
        (1495,'苗力摩随大林','苗力摩、随大林','并列人名'),
        (1501,'摇了我吧','饶了我吧','急于打断对方调侃'),
        (1515,'追进了距离','追近了距离','接近追赶对象'),
        (1515,'奋力以扑','奋力一扑','动作紧接制服'),
        (1519,'笑到','笑道','引话语'),
        (1527,'***','***','第一组逐符读，非姓名还原'),
        (1535,'***','***','第二组逐符读，不擅作同一人'),
        (1541,'要人好多人','要让好多人','谈处置引起的难题，疑使役词')]:
        n=int(i>=1425);r=i-(1425 if n else 1341)
        j=a[i].index(x)+1
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'ward-compare':peers,'ward-repeats':repeats,'ward-events':sequence,'ward-lines':lines,'ward-readings':trials,'ward-coverage':coverage}
    if str(v)!='-':out.update({'ward-receipts':receipts})
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-482.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='ward-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        if str(args.private)=='-'and k=='ward-compare':expected=expected[:3]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
