"""S0289-14。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-14'
BASE='adb2d7a1729851ef0ffc588a8ff403fd554bac7a'
FP='7075e7b711173870bc48f8caad395e77a3ea1898212a90629f7ac2fdd3546b64'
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
    prior={K,K+'-01',K+'-02',K+'-03',K+'-05',K+'-06',K+'-08',K+'-16',K+'-23',K+'-26',K+'-28',K+'-30'}
    keys=(K,'闲逛','探望随大林','公私两事','张随便','赵慢熊','赵曼熊','精文组','随大林','这随便','椰娃','指导员','秘书背调','532528169','精神文明工作协调小组',FP[:12])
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
    relevant=[ann[0]]+[parts[z-1]for z in [1,3,5,13,14,15,16,22,25]]
    assert all(stamp(x)<stamp(y)for x,y in zip(relevant,relevant[1:]))
    for r,m in zip(relevant,['目录第29行','前选，成员表中姓名','前选，姓氏异写','前选，秘书名额','出事与救护，未选','本选，探视与两事交代','转访芳草地，未选','前选，出院后','周围其人，未选','前选，回指赵慢熊评语']):
        sequence.append([K,r['发文号'],r['楼层'],r['日期'],r['分区'],r['顺序'],r['分件名'],m,r['分件 SHA-256'],r['阅读地址']])
    assert not any(z['分件']=='14'for z in rows('cloud/edits-013'))
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源']]
    for n,(c,q,r)in enumerate(zip(ch,idx,parts),1):
        assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
        assert c['原分件SHA256']==r['分件 SHA-256']
        pick={1:K+'-01',2:K+'-02',6:K+'-06',7:K+'-06',8:K+'-08',9:K+'-08',10:K+'-08',23:K+'-23',24:K+'-23',25:K+'-23',3:K+'-03',4:K+'-03',5:K+'-05',14:B,16:K+'-16',17:K+'-16',26:K+'-26',27:K+'-26',28:K+'-28',29:K+'-28',30:K+'-30'}.get(n,'')
        if n in [1,2,5]:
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
        toc=[r for r in read(root/'chapters-474.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a=dict(enumerate(s.splitlines(),951))
    pieces=[(folder/'001.txt').read_bytes()]
    c=ch[13]
    assert raw==pieces[0]and sha(raw)==FP==c['原分件SHA256']==c['整理SHA256'] and len(raw)==6690 and len(norm(s))==1902
    assert len(toc)==1 and len(a)==65 and len(set(q for q in a.values()if q))==33
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert len(''.join(s.split()))==2209 and not re.search(r'[*＊□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==39 and s.count('‘')==0
    assert [i for i,r in a.items()if re.search('唱|乐队|歌|音乐|曲子|哼',r)]==[985]and '哼了一声'in a[985]
    assert list(toc[0].values())==[B,'1','闲逛','1','65','2209',FP,c['来源']]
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
                assert shared in '我们的元老院精神文明工作协调小组办公室副主任专员正厅级张随便'
                repeats.append([B,k,i,j,m,'张随便的职衔、姓名或职衔前缀',sha(shared)])
    receipts=[['项目表','SHA256','题名及发文等检索命中数']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M
        assert b''.join(mother.splitlines(True)[950:1015])==raw
        assert len(norm(b''.join(mother.splitlines(True)[:950]).decode()))==31214
        assert norm(mother.decode())[31214:33116]==text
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
            assert not any(k in t for k in keys)
            receipts.append([file.name,sha(file.read_bytes()),0])
        assert len(receipts)==8
        lamp=[['待核号','对读号','署名','依据','件号','行号','件内行','列','定位','行SHA256','该件SHA256','意义','来源']]
        assert cat['S0601']['署名']==cat['S0359']['署名']=='晚到的约瑟'
        assert cat['S0601']['分类']=='B'and jobs['S0601']['可开始制作']=='待核'
        lamps={}
        for key,group,tests in [
            ('S0601','055',[(151,'**','人称宾语，惹恼与刺激等均可通'),(203,'石三的脾气','回述担忧发脾气，未重述动词'),(473,'**','企划院的规划形象，原字未解'),(475,'工业口','后文转述不满'),(479,'瞎指挥','指挥一词两字明写'),(481,'第一化肥厂','交代迁厂方案'),(483,'选择','议案去取交代收束')]),
            ('S0359','047',[(387,'刺激','名词'),(2203,'刺激','动词，宾语为生产'),(2279,'瞎BB','口语写法之一'),(3239,'鸡巴','另种俗语写法，此处名词'),(4469,'刺激','修饰说话内容'),(5377,'瞎BB','再见字母写法'),(6921,'企划院瞎搞','同机构另一个动词')])]:
            root=v/'cloud'/group/key
            bb=(root/'02 整理正文.txt').read_bytes()
            assert sha(bb)==cat[key]['存本SHA256']
            parts2=[z for z in parse(old('sources/cloud/chapters-'+group+'.csv')) if z['编号']==key]
            tx=['']+bb.decode().splitlines();lamps[key]=tx
            if key=='S0601':
                assert [j for j,q in enumerate(tx)if '**'in q]==[151,473]
                assert len(parts2)==9
                assert b''.join((root/f'分章/{n:03}.txt').read_bytes()for n in range(1,10))==bb
                c3=[r for r in parse(old('sources/collection-3-parts.csv'))if r['编号']==key and r['分区']=='正文']
            for j,word,why in tests:
                row,=[z for z in parts2 if int(z['起行'])<=j<=int(z['止行'])]
                n=int(row['顺序']);l=j-int(row['起行'])+1
                frag=(root/f'分章/{n:03}.txt').read_bytes()
                assert sha(frag)==row['SHA256'] and frag.decode().splitlines()[l-1]==tx[j]
                if key=='S0601':
                    path,=v.glob(f'library/*官坛三辑/分书/S0601 */分件/{n:03} *.txt')
                    assert sha(path.read_bytes())==c3[n-1]['分件 SHA-256']
                    assert row['来源']==c3[n-1]['阅读地址']
                    if j in (151,473):assert tx[j]==path.read_text().splitlines()[l-1]
                assert word in tx[j],(j,word)
                lamp.append(['S0601',key,cat[key]['署名'],group+'稿',n,j,l,tx[j].index(word)+1,word,sha(tx[j]),sha(frag),why,row['来源']])
        index,=v.glob('library/*总集/底稿索引.csv')
        di=read(index)
        for k,no,j,w,reason in [('1022','0008',11,'企划院瞎几把规划','同一事件另作叙述，主语及连接语不同'),('1008','84',21,'企划院瞎几把搞','同一机构，修松涛等另一议题')]:
            z,=[r for r in di if r['卷号']==k and r['原序']==no]
            bb=(index.parent/z['文件']).read_bytes()
            assert sha(bb)==z['SHA256']
            line=bb.decode().splitlines()[j-1]
            if k=='1022':
                q=lamps['S0601'][473].split('将')[-1]
                assert q.replace('**','几把') in line and '第一化肥厂规划丑闻' in line
                assert lamps['S0601'][473].replace('**','几把')not in line
            lamp.append(['S0601',k,z['作者'],'总集原序',no,j,j,line.index(w)+1,w,sha(line),sha(bb),reason,z['来源']])
        previous,=v.glob('library/*/大图书馆五处拟校.csv')
        assert sha(previous.read_bytes())=='fda771a85113b3d8c62d440b822876d48d6d21f5c645cd5d71ce4f495e196607'
        for row in parse(old('sources/cloud/meeting-sources-432.csv')):
            if row['编号']!='2295':continue
            no=int(row['件']);j=int(row['官坛分件行']);col=int(row['行内首位'])
            z,=[x for x in read(previous)if x['章序']==str(no)and x['对照字']=='刺激']
            assert z['本楼去空白后字位']==row['去空白字位'] and z['原符号']=='**'and z['论坛楼层']==row['原楼']
            frag,=v.glob(f'library/*/分书/2295 */分件/{no:03} *.txt')
            line=frag.read_text().splitlines()[j-1]
            assert line.index('刺激')+1==col and sha(line)==row['明字行SHA256']
            assert sha(line.replace('刺激','**',1))==row['原形行SHA256']
            lamp.append(['S0601','2295',cat['2295']['署名'],'旧拟校记录与明字件',no,j,j,col,'刺激',sha(line),sha(frag.read_bytes()),'同站其他作品，星位据拟校记录反算',row['原楼']])
        assert len(lamp)==19
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    marks={
        65:('赵慢熊','精文组成员名单'),99:('早慢熊','更早的姓名异写，郭逸与1935同列'),257:('随大林一个','此前不增秘书'),857:('交给他','安抚工作委托的用字'),897:('怕了','957露怯所指'),925:('清洗伤口','伤情与椰娃护理'),949:('抓回来','上一题仍是追捕命令'),
        951:('睁开眼','醒来，床尾探视者'),953:('四天四夜','说明时距及照护者'),955:('首长','回应'),957:('露怯','回问事发时情形'),959:('听进去了','本人确认听到及采取行动'),961:('受奖词','英雄与已婚境况'),963:('您这是要','追问'),965:('独当一面','引出随大林去向'),967:('我','迟疑'),969:('军队','提出去处'),971:('犹豫','尚未答应'),973:('副指导员','建议试点职位'),975:('周围','周都督，1743再提此人'),977:('批准','获准的是改革动议'),979:('好好想想','留本人考虑'),981:('连山剿匪','另一人林列受伤'),983:('箨雒','询问联络'),985:('哼了一声','语气动作，非引唱'),987:('身体要紧','嘱休养，探视结束'),
        989:('四个寨子','转场喝茶，赵慢熊谈及先前抓捕'),991:('投送力量','张随便回应'),993:('听证会','仍须质询'),995:('控制起来','解释决断'),997:('被质询','两人均非主持者'),999:('公私各一','正式提出两事，公事交后续追查'),1001:('不管了','追问分工'),1003:('要进度','精文组仍协调'),1005:('那私呢','应下公事，转问私事'),1007:('名单','递交秘书背调人选'),1009:('主动','对方已看名单'),1011:('快办','来意'),1013:('不合格','问备选方案'),1015:('蒸包学员','备选方案，饮尽茶水离场'),
        1017:('芳草地','换访校方'),1045:('任天堂案','另为旧案而来'),1051:('工作助手','后文临时调拨苗力摩'),1113:('刚出院','第16题出院后同行'),1743:('周围这个人','同人姓名语法'),1935:('赵慢熊','职务名单再证姓氏'),2101:('杀伐果决','追述989行评价')}
    assert [i for i in range(951,1016,2)if i not in marks]==[]
    assert '蒸包'in a[1011]and '背调'in a[1007]and '杀伐果决'in a[989]
    if str(v)!='-':
        assert [i for i,z in a.items()if '赵慢熊'in z]==[65,989,993,1009,1051,1543,1935,2027,2101,2375]
        assert [i for i,z in a.items()if '早慢熊'in z]==[99]
    for i,(key,why)in marks.items():
        if i not in a:continue
        line=a[i]
        j=line.index(key)+1
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-950 if 951<=i<=1015 else '',j,why,sha(line),q['来源']])
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,x,y,reason in [
        (957,'露怯的话','露怯的话','承前897，保留口语两个的'),
        (959,'不不”','不不。”','答话之后转动作，可停顿'),
        (975,'周围——','周围——','后接周都督，1743作人名'),
        (975,'衷心','忠心','日月可鉴及部属拥立设想，同音候读'),
        (975,'心形失衡','心态失衡','外部打压和内部批判下的心理反应，亦可能指心情，不定原意'),
        (975,'果桃','果桃','保留原文所用称呼，不推补人物全名'),
        (977,'明秋何鸣','明秋、何鸣','人物并列，建议停顿，不加顿号入正文'),
        (977,'朱鸣夏聂义峰','朱鸣夏、聂义峰','人物并列，建议停顿'),
        (979,'有和林列和箨雒','有跟林列和箨雒','前和作介词，后和作连词，原字可读'),
        (985,'“他”','“他……”','后文转过脸发声，语气停顿'),
        (999,'教给','交给','前有857委托工作，后有1001至1005承接分工，不作教授理解')]:
        n=0;r=i-951
        j=a[i].index(x)+1
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'visit-repeats':repeats,'visit-events':sequence,'visit-lines':lines,'visit-readings':trials,'visit-coverage':coverage}
    if str(v)!='-':out.update({'visit-receipts':receipts,'visit-lamp':lamp})
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-474.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='visit-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
