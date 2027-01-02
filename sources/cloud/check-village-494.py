"""S0289-11。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-11'
BASE='07fb022e7fbab768fb4eaa81d7ff94eac994cdf9'
FP='dc4ae749c9013dcc8e90c8d622685c1aea2adcdf002cdc6676bbfa6957189f24'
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
    assert sorted(hits)==[('1010','0380'),('2025','535'),('2025','538'),('2123','1')],hits
    assert n==3523
    print('历史总集',n)
def build(v,p,stage=None,all_files=False):
    def old(f):return subprocess.check_output(['git','-C',str(p),'show',BASE+':'+f])
    def rows(f):return [z for z in parse(old('sources/'+f+'.csv'))if z['编号']==K]
    jobs={z['编号']:z for z in parse(old('production/list.csv'))}
    cat={z['编号']:z for z in parse(old('sources/cloud/catalog.csv'))}
    prior={K,K+'-01',K+'-02',K+'-03',K+'-05',K+'-06',K+'-08',K+'-14',K+'-15',K+'-16',K+'-18',K+'-20',K+'-23',K+'-26',K+'-28',K+'-30'}
    keys=(K,'黎寨风波','对策','这随便','张随便','随大林','随维利','戈锌铁','倪琼布','卢椰娃','532526512','532526986','532527365',FP[:12])
    assert {k for k,r in jobs.items()if any(x in r['作品']for x in (*keys,'突变','回程'))}==prior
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
    assert [q['目录行']for q in idx[10:13]]==['23','25','27']
    assert [q['目录题名']for q in idx[10:13]]==['20楼：突变','29楼：对策','34楼：回程']
    assert [q['发文号']for q in idx[10:13]]==['532526512','532526986','532527365']
    relevant=[ann[0]]+parts[:29]+[ann[1],parts[29]]
    assert all(stamp(x)<stamp(y)for x,y in zip(relevant,relevant[1:]))
    assert len({r['发文号']for r in relevant})==32
    assert sha('文笔烂，大纲无，不保证更新'+chr(10)*2+(chr(10)*2).join(q['目录题名']for q in idx)+chr(10))==ann[0]['分件 SHA-256']
    for r in relevant:
        m='本批全题'if r in parts[10:13]else '写作声明和30项目录'if r==ann[0] else '作者致谢及案件完结说明'if r==ann[1]else '已分选'
        sequence.append([K,r['发文号'],r['楼层'],r['日期'],r['分区'],r['顺序'],r['分件名'],m,r['分件 SHA-256'],r['阅读地址']])
    assert [(z['分件'],z['存本行'])for z in rows('cloud/edits-013')if z['分件']in ('11','12','13')]==[('12','821')]
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章'
        toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
        assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='这随便'
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(root/'chapters-494.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a=dict(enumerate(s.splitlines(),659))
    pieces=[(folder/f'{n:03}.txt').read_bytes()for n in (1,2,3)]
    assert raw==b''.join(pieces)and sha(raw)==FP and len(raw)==31211 and len(norm(s))==8902
    assert len(toc)==3 and len(a)==291 and len(set(q for q in a.values()if q))==146
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert len(''.join(s.split()))==10338 and not re.search(r'[＊□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==160 and s.count('‘')==6 and s.count('*')==2 and a[929][1:3]=='**'
    assert [i for i,r in a.items()if '唱'in r]==[685,687] and not any(c in a[685]+a[687]for c in '“”‘’')
    assert a[685][127]=='从'and a[685][139]=='、' and a[685][147]=='到' and a[685][152]=='到'
    assert a[685][160:162]==a[685][169:171]=='再到'and a[685][211:213]=='唱到'and a[685][221:224]=='的时候'
    assert len(a[685])==258 and len(a[687])==175 and '水源'in a[687]and '吃饭'in a[687]
    titles=[['母号','发文号','母行','原楼行','首位','末位','成分','片段SHA256']]
    for i,f,l,m in [(685,1,127,'途经见闻及同行合唱的叙述'),(685,128,139,'领词及首个题称'),(685,140,146,'顿号及并列题称'),(685,147,151,'到引出的题称'),(685,152,159,'到引出的题称'),(685,160,168,'再到引出的题称'),(685,169,179,'再到引出的题称'),(685,180,210,'声响及环境描写'),(685,211,213,'叙述唱到某一曲目'),(685,214,221,'改拟曲目名，作宾语'),(685,222,258,'时间结构及回应，未听清内容'),(687,1,13,'唱毕遇水'),(687,14,175,'停下吃饭和休息')]:
        titles.append([K,idx[10]['发文号'],i,i-658,f,l,m,sha(a[i][f-1:l])])
    fixes=[['编号','母行','原楼行','位','处理','原行SHA256','选本行SHA256','原分件SHA256','013分件SHA256','发布分件SHA256']]
    for i,(start,end)in enumerate([(1,94),(95,200),(201,291)]):
        c=ch[10+i];r=pieces[i]
        assert i==2 or r.endswith(bytes([10,10]))
        d=r if i==2 else r[:-1]
        assert sha(d)==c['整理SHA256']
        if i==1:
            q=d.decode().splitlines(True)
            t=q[68];assert t[97]=='”'
            q[68]=t[:97]+t[98:]
            fixes.append([B,821,69,98,'沿用013补闭引，撤一符可回原件',sha(q[68][:-1]),sha(t[:-1]),c['原分件SHA256'],sha(d),sha(r)])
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
                assert shared in '看到我们的元老院精神文明工作协调小组办公室副主任专员正厅级张随便说',shared
                repeats.append([B,k,i,j,m,'张随便的职衔、姓名或紧连用字',sha(shared)])
    links=[['选本','起题','止题','母稿起行','母稿止行','非空白字符','字节','选本SHA256','说明']]
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源','选件','分章SHA256','分章字符','版本说明','九辑原分件SHA256']]
    edges=[1,2,3,5,6,8,11,14,15,16,18,20,23,26,28,30,31]
    assert {K+f'-{i:02}'for i in edges[:-1]}==(prior-{K})|{B}
    cut,=parse(old('sources/cloud/briefing-cut-455.csv'))
    assert cut['母行']=='2155' and cut['独立引唱含引号']=='1–34'
    merged=[];pub=[]
    for st,end in zip(edges,edges[1:]):
        k=K+f'-{st:02}';root='sources/cloud/text/'+k
        x=raw if k==B else old(root+'/manuscript.txt')
        if k!=B:
            assert sha(x)==cat[k]['存本SHA256'] and jobs[k]['可开始制作']=='是'and cat[k]['分类']=='A'
        pub.append(x)
        cc=[]
        for n in range(st,end):
            i=n-st+1;c=ch[n-1];q=idx[n-1];r=parts[n-1]
            assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
            assert c['原分件SHA256']==r['分件 SHA-256']
            blob=pieces[i-1]if k==B else old(root+f'/chapters/{i:03}.txt')
            cc.append(blob)
            pad=n+1<end
            item=blob[:-1]if pad else blob
            assert not pad or blob.endswith(bytes([10,10]))
            chars=len(''.join(item.decode().split()))
            if n!=26:assert sha(item)==c['整理SHA256'] and chars==int(c['整理字符'])
            else:
                assert sha(item.decode().splitlines()[24])==cut['叙事SHA256'] and chars+34==int(c['整理字符'])
            merged.append(item)
            coverage.append([K,n,c['题名'],q['发文号'],c['起行'],c['止行'],c['整理SHA256'],k,'本批全题'if k==B else '此前已选',c['来源'],i,sha(blob),chars,('保留题间空行'if pad else '与013件一致')if n!=26 else '保留题间空行，2155首34位仅原位指纹',c['原分件SHA256']])
        assert b''.join(cc)==x
        links.append([k,st,end-1,ch[st-1]['起行'],ch[end-2]['止行'],len(''.join(x.decode().split())),len(x),sha(x),'第455批引唱仅留位置'if st==26 else '逐题合原013稿'])
    assert len(merged)==30 and len(pub)==16
    assert bytes([10]).join(pub)==bytes([10]).join(merged)
    assert sum(z[5]for z in links[1:])==88203==int(cat[K]['非空白字符'])-34
    controls=[['对读号','题名','命中原行','位','词例','对读行SHA256']]
    for k in ('2767','S0102','S0175'):
        z=old('sources/cloud/text/'+k+'/manuscript.txt')
        assert sha(z)==cat[k]['存本SHA256']
        for i,line in enumerate(z.decode().splitlines(),1):
            if '特侦分队'in line:controls.append([k,cat[k]['作品'],i,line.index('特侦分队')+1,'特侦分队',sha(line)])
    assert len(controls)==8
    receipts=[['项目表','SHA256','回程或突变的命中数','所在卷号']]
    others=[['对照卷','原序','书目','篇题','指纹','本选归一偏移','对照归一偏移','最长连续字数','关系']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M
        assert b''.join(mother.splitlines(True)[658:949])==raw
        assert len(norm(b''.join(mother.splitlines(True)[:658]).decode()))==22312
        assert norm(mother.decode())[22312:31214]==text
        a=dict(enumerate(mother.decode().splitlines(),1))
        assert [i for i,q in a.items()if '*'in q]==[257,929,1045,1527,1535]
        assert sha(a[2155])==cut['原行SHA256'] and sha(a[2155][:34])==cut['原位SHA256']
        keep=mother.decode().splitlines(True)
        keep[2154]=keep[2154][34:]
        assert ''.join(keep).encode()==bytes([10]).join(pub)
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
            hits=[r for r in read(file)if any(w in str(r)for w in ('突变','回程'))]if file.suffix=='.csv'else[]
            if file.name in ('逐集视频.csv','底稿对照.csv'):
                assert {(q['卷号'],q.get('分P',q.get('原序')))for q in hits}=={('2002','24'),('2013','16')}
                assert all(jobs[r['卷号']]['已生成音频']=='是'for r in hits)
                if file.name=='逐集视频.csv':assert all(r['BV']in jobs[r['卷号']]['BV']for r in hits)
            else:assert not hits and not any(x in t for x in ('突变','回程'))
            receipts.append([file.name,sha(file.read_bytes()),len(hits),'、'.join(sorted(r['卷号']for r in hits))])
        assert len(receipts)==8
        def longest(t):
            for n in range(16,0,-1):
                find={text[i:i+n]:i for i in range(len(text)-n+1)}
                for j in range(len(t)-n+1):
                    pos=find.get(t[j:j+n])
                    if pos is not None:return [pos,j,n]
            return [-1,-1,0]
        book,=v.glob('library/*总集/底稿索引.csv')
        for r in read(book):
            k=r['卷号'];seq=r['原序']
            if (k,seq)not in [('1010','0380'),('2025','535'),('2025','538'),('2123','1'),('2002','24'),('2013','16')]:continue
            b=(book.parent/r['文件']).read_bytes()
            assert sha(b)==r['SHA256']
            g=longest(norm(b.decode('utf-8-sig')))
            if k in ('2002','2013'):assert g[2]<15
            else:assert g[0]==2591 and g[2]==15
            others.append([k,seq,r['作品'],r['篇名'],sha(b),*g,'同题词异作'if g[2]<15 else '拟声三连'])
        b=(v/'cloud/023/2123/02 整理正文.txt').read_bytes()
        assert sha(b)==cat['2123']['存本SHA256'] and longest(norm(b.decode()))==[2591,253,15]
        others.append(['2123','选本',cat['2123']['作品'],'023',sha(b),2591,253,15,'拟声三连'])
        assert text[2591:2606]=='duang'*3 and len(others)==8
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    marks={547:'一排士兵',551:'军官姓名',555:'另有任务',567:'南宝煤矿',633:'卢椰娃在南宝',657:'婚礼前题结束',659:'山道回述婚礼，倪琼布',665:'商人身份',669:'请假',675:'启程途中',685:'七个曲目题称及环境描写，详位置表',687:'到水源吃饭',689:'端碗应答',699:'合影解释前题如何认出',709:'石子',711:'捉到孩子',723:'黎语交谈',727:'放孩子离开',731:'拾得小册子',733:'看拼音，拟声Duang三次',737:'随维利读册',749:'随大林接册',751:'等待张随便表态',753:'直接回应',761:'请头人',771:'联系临高求援',789:'村寨对比',795:'个人选择',797:'回答',799:'军士答话',801:'保护选择的权利，疑军名',803:'众人回应',805:'向士兵交代',809:'八位头人',821:'合伙，沿013补闭引',837:'白天小册子再现',849:'意外',853:'绑住头人',857:'连夜出发与安抚分工',859:'接开拔，南宝',861:'四十人原始构成与分兵',873:'敌袭',879:'反击',881:'伏波军山地部队',887:'卢椰娃参与救治',889:'伏波军侧应',915:'击退来敌',923:'手臂划伤',925:'处理伤口',927:'林中人影',929:'第2及3位双星，逐符读，不拟原字',931:'倪琼布澄清身份',935:'支援已来',937:'山地连先遣队长',939:'询问人数',941:'援军先到十人，另有人在途',943:'带回俘虏及情况',945:'问临高回电',947:'误读回电',949:'纠正并分队，未写后续搜捕结果',951:'转入已选14题，随大林醒来',953:'四日后',959:'随大林回述行动',1045:'另选第15题三枚星号，非双星还原依据'}
    for i in sorted(set(range(659,950,2))|set(marks)):
        if i not in a:continue
        line=a[i]
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-658 if 659<=i<=949 else '',2 if i==929 else 1,marks.get(i,'原段照录'),sha(line),q['来源']])
    assert a[929][3]=='的'and '还没喊完'in a[931]and '倪琼布'in a[931]
    assert all('报告首长'in a[i]for i in [935,937,947])and '一排'in a[861]
    assert all('伏波军'in a[i]for i in [861,881,889,907,911])
    assert all('倪琼布'in a[i]for i in [659,931,943,949])
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,x,y,reason in [
        (709,'差着身子','擦着身子','石子险些击中'),
        (723,'预言','语言','本段先写黎语交谈'),
        (723,'卸下了方便','卸下了防备','717行防备与后来笑容'),
        (753,'两个月钱','两个月前','回忆上次到访'),
        (759,'交他们过来','叫他们过来','761请人'),
        (761,'难保','南宝','567、633及859同地名读音，保留原字'),
        (771,'难保','南宝','同上，电报受方'),
        (793,'而是是','而是','疑重字'),
        (795,'解释','接受','797随即回答不接受'),
        (801,'放不进','伏波军','FBJ同首字母，799军士答、803众人应，861、881、889军名互证'),
        (843,'抖看过','都看过','询问与会诸人'),
        (851,'惊醒','警醒','提醒警惕'),
        (853,'不在挣扎','不再挣扎','随后被捆'),
        (857,'难保','南宝','859写回南宝'),
        (867,'纠正到','纠正道','引语后提示'),
        (877,'收到攻击','受到攻击','找掩体'),
        (927,'一对人','一队人','931倪琼布带人返回，未交代人数，原字亦可'),
        (929,'**','**','逐个读星号，情绪由后文判断，未补词'),
        (937,'报道','报到','先遣队抵达'),
        (941,'不管是在','报告首长','BGSZ同首字母，935、937、947三次同形，939问人数'),
        (941,'特诊分队','特侦分队','同音，其他作品仅旁证，不排除医疗支援'),
        (947,'廉价行事','廉价行事','下行明纠，保留笑点'),
        (949,'琼步','琼布','同段前一句点明倪琼布')]:
        n=int(i>=753)+int(i>=859);r=i-[659,753,859][n]
        j=a[i].index(x)+1
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'village-links':links,'village-titles':titles,'village-controls':controls,'village-fixes':fixes,'village-repeats':repeats,'village-events':sequence,'village-lines':lines,'village-readings':trials,'village-coverage':coverage}
    if str(v)!='-':out.update({'village-receipts':receipts,'village-others':others})
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-494.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='village-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
