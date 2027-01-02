"""S0289-05。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--wiki 原书库根] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-05'
BASE='3ca6b594ced298de0ee5375f9b1705a8e7bb44bd'
FP='f78c10ed33df7a2a2ef3ecd7f964dfe0cf3346f124af7093457c82070611b17b'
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
    n=0
    for z in read(idx):
        if not z['文件']:continue
        raw=(idx.parent/z['文件']).read_bytes()
        assert sha(raw)==z['SHA256']
        y=norm(raw.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            assert not any(y[i:i+15]in long for i in range(len(y)-14)),(z['卷号'],z['原序'])
    assert n==3523
    print('历史总集',n)
def build(v,p,stage=None,all_files=False,wiki=None):
    def old(f):return subprocess.check_output(['git','-C',str(p),'show',BASE+':'+f])
    def rows(f):return [z for z in parse(old('sources/'+f+'.csv'))if z['编号']==K]
    jobs={z['编号']:z for z in parse(old('production/list.csv'))}
    cat={z['编号']:z for z in parse(old('sources/cloud/catalog.csv'))}
    prior={K,K+'-01',K+'-02',K+'-03',K+'-06',K+'-08',K+'-23',K+'-26',K+'-28',K+'-30'}
    assert {k for k,r in jobs.items()if re.search('办公厅谈话|张随便|精文组|这随便|侯视长|王恺|司凯德|斯凯德|秘书衔|阶梯计划',r['作品'])}==prior|{'2250','2249','2844','2844-R'}
    assert jobs['2844']['已生成音频']=='是' and '48/48' in jobs['2844']['制作范围'] and '旧版'in jobs['2844']['底稿范围']
    assert jobs['2844-R']['已生成音频']=='未见' and '重开版'in jobs['2844-R']['作品']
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
    relevant=[ann[0]]+parts[1:7]+parts[17:29]+[ann[1],parts[29]]
    assert all(stamp(x)<stamp(y)for x,y in zip(relevant,relevant[1:]))
    for r,m in zip(relevant,['目录11行','前选，回临高','前选，初任与校园视察','前选，会议与散会走访','本选，调任及秘书两事','前选，入场赴会','前选，晚宴下半','教师家中出事','另起伤人疑点，留原位','现场初查','梁逸峰受伤','失踪线索及医院相遇','前选，陈洛遇刺','前选，三案并议','前选，搜捕收束','前选，买花与谈话起因','前选，询问及移交','书信前半','书信收尾，复核口供','作者另称本案完结','符有家处置与总结会']):
        sequence.append([K,r['发文号'],r['楼层'],r['日期'],r['分区'],r['顺序'],r['分件名'],m,r['分件 SHA-256'],r['阅读地址']])
    assert [(z['存本行'],z['依据'])for z in rows('cloud/edits-013')if z['分件']=='29']==[('2471','下一段段首闭引归位'),('2473','闭引归上段')]
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源']]
    for n,(c,q,r)in enumerate(zip(ch,idx,parts),1):
        assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
        assert c['原分件SHA256']==r['分件 SHA-256']
        pick={1:K+'-01',2:K+'-02',6:K+'-06',7:K+'-06',8:K+'-08',9:K+'-08',10:K+'-08',23:K+'-23',24:K+'-23',25:K+'-23',3:K+'-03',4:K+'-03',5:B,26:K+'-26',27:K+'-26',28:K+'-28',29:K+'-28',30:K+'-30'}.get(n,'')
        if n in [1,2]:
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
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章'
        toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
        assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='这随便'
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(root/'chapters-466.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a=dict(enumerate(s.splitlines(),235))
    pieces=[(folder/'001.txt').read_bytes()]
    assert pieces[0]==raw and sha(raw)==FP==ch[4]['整理SHA256'] and len(raw)==6454 and len(norm(s))==1831
    assert len(toc)==1 and len(a)==47 and len(set(q for q in a.values()if q))==24
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert len(''.join(s.split()))==2137 and not re.search(r'[＊□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==38 and s.count('‘')==1 and not re.search('唱|乐队|歌|音乐|曲子',s)
    assert s.count('*')==1 and a[257].index('*')==341 and '他的几个养子王恺*都挂了秘书衔'in a[257]
    assert '我们另外安排人去'in a[249]and '有没有别的人选'in a[271]
    punctuation=[['编号','母稿行','原楼行','首位','原字','013字','九辑原行SHA256','013行SHA256','来源']]
    origlines=a.copy()
    c=ch[4]
    assert c['发文号或分区']=='532525140' and idx[4]['目录行']=='11'
    assert list(toc[0].values())==[B,'1','办公厅谈话','1','47','2137',FP,c['来源']]
    assert a[269][269:272]=='‘僚’'
    origlines[269]=a[269][:269]+'“僚”'+a[269][272:]
    for col in (270,272):
        punctuation.append([B,269,35,col,origlines[269][col-1],a[269][col-1],sha(origlines[269]),sha(a[269]),c['来源']])
    assert sha(chr(10).join(origlines.values())+chr(10))==c['原分件SHA256']
    overlap=[['对读号','作品','作者','原序','题名','对读SHA256','本选归一起位','对读归一起位','最长同文','原址']]
    analog=[['参考号','旧页行','历史总集2844行','036位置','首位','定位词','总集合卷行SHA256','核对依据','来源']]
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
                assert k in ['S0289-03','S0289-06','S0289-08','S0289-23','S0289-26']
                assert shared in ('元老院精神文明工作协调小组办公室副主任专员正厅级张随便','元老院精神文明工作协调小组办公室副主任专员正')
                repeats.append([B,k,i,j,m,'张随便的职衔和姓名'if m==27 else '文天明与张随便职衔起首相同',sha(shared)])
    assert len(repeats)==14
    receipts=[['项目表','SHA256','已制2844旧版集数']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M
        assert b''.join(mother.splitlines(True)[234:281])==raw
        assert len(norm(b''.join(mother.splitlines(True)[:234]).decode()))==8974
        assert norm(mother.decode())[8974:10805]==text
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
            assert not any(k in t for k in (K,'张随便','精文组','精神文明工作协调小组','这随便','532525140','532521281','办公厅谈话','秘书衔','王恺','司凯德','斯凯德','侯视长','随大林','明朗','萧子山','慕敏',FP[:12]))
            hit=[r for r in read(file) if r.get('书名')=='阶梯计划'] if file.suffix=='.csv' else []
            if file.name in ['八部制作清单.csv','八部备份核验.csv']:
                assert sorted(int(r.get('分集')or r.get('集号'))for r in hit)==list(range(1,49))
                assert all('避冬圣地北海道'not in str(r)for r in hit)
            else:assert not hit
            receipts.append([file.name,sha(file.read_bytes()),len(hit)])
        assert len(receipts)==8
        from difflib import SequenceMatcher
        ix,=v.glob('library/*总集/底稿索引.csv')
        z,=[r for r in read(ix) if r['卷号']=='2844' and r['原序']=='1']
        hist=(ix.parent/z['文件']).read_bytes()
        assert sha(hist)==z['SHA256']=='9c3a40eb9569199f89a4c9600603d9c315d7de2dc4d0c99798c851cf4da524f3'
        h=['']+hist.decode().splitlines()
        rdir=v/'cloud/036/2844-R'
        rev=(rdir/'02 整理正文.txt').read_bytes()
        assert sha(rev)==cat['2844-R']['存本SHA256']
        rr=['']+rev.decode().splitlines()
        aux=(rdir/'附录/004.txt').read_bytes()
        chapter=next(x for x in parse(old('sources/cloud/chapters-036.csv'))if x['编号']=='2844-R'and x['顺序']=='38')
        contact=next(x for x in parse(old('sources/cloud/annex-036.csv'))if x['编号']=='2844-R'and x['顺序']=='4')
        assert chapter['SHA256']==sha((rdir/'分章/038.txt').read_bytes())and contact['SHA256']==sha(aux)
        assert rr[2165:2262]==(rdir/'分章/038.txt').read_text().splitlines()
        y=['']+aux.decode().splitlines()
        if wiki:
            wb=subprocess.check_output(['git','-C',str(wiki),'show','a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/阶梯计划.txt'])
            assert sha(wb)=='a1ef467fe6eea6c4c324384a220cb78ba7fccafb3d415833eb5ce38d871fb85a'
            w=['']+wb.decode().splitlines()
        for i,j,r,keyword,note in [(2324,2257,0,'避冬圣地北海道','重开版第二部第八章'),(2329,2259,-1,'王恺','原注致谢西加勒比公司作者'),(2331,2261,-3,'王恺','本章主要作者说明'),(2333,2263,-5,'正文开始','说明与正文分界'),(2337,2265,2167,'王恺','殖民部同场'),(2389,2317,2219,'斯凯德','姓名异写，不据此改司字'),(2391,2319,2221,'王恺玄','点名与回话'),(2417,2345,2247,'王恺玄','登州孤儿自报'),(2425,2353,2255,'王恺迪','临高孤儿自报'),(2431,2359,2261,'王恺玄、王恺迪','并列两人，末字不同'),(2431,2359,2261,'名字前两个字都是用王恺为开头','回述收养与共同命名'),(2434,2361,0,'旧版','此后才进入旧版')]:
            ln=h[j]
            if r:assert ln==(rr[r] if r>0 else y[-r])
            if wiki:assert ln==w[i].strip('= ')
            ref=('正文'+str(r)if r>0 else '附录4第'+str(-r)+'行'if r<0 else '见旧页分界')
            analog.append(['2844-R'if i<2434 else '2844',i,j,ref,ln.index(keyword)+1,keyword,sha(ln),note,z['来源']+'#L'+str(i)])
        for k,d,who,title,url in [('2844',hist,z['作者'],'历史总集合并稿，含重开及旧版',z['来源']),('2844-R',rev,cat['2844-R']['署名'],cat['2844-R']['作品'],cat['2844-R']['来源']),*[(k,old('sources/cloud/text/'+k+'/manuscript.txt'),cat[k]['署名'],cat[k]['作品'],cat[k]['来源'])for k in ['2249','2250']]]:
            if k!='2844':assert sha(d)==cat[k]['存本SHA256']
            m=SequenceMatcher(None,text,norm(d.decode()),autojunk=False).find_longest_match()
            assert m.size<15
            overlap.append([k,title,who,'全件','逐文比对',sha(d),m.a+1,m.b+1,m.size,url])
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    if str(v)!='-':
        assert [i for i,x in a.items()if '王恺'in x or '王胖子'in x]==[257]
        assert '王恺玄'not in s and '王恺迪'not in s and '阶梯计划'not in s
        assert a[257].count('王恺')==2 and a[257].count('*')==1
        assert '林列，随大林和纪箨雒'in a[111] and '林列、随大林和纪箨雒'in a[257]
        assert '侯视长'in a[2477]and '萧主任'in a[1007]
    for i,key,why in [
        (91,'走马上任','前题交代履新'),(111,'林列','三名学生次序与257对应'),(231,'不用陪','前题已别教师'),(233,'单身','前题结尾，与279玩笑呼应'),
        (235,'峰兄','以玩笑开场'),(237,'萧子山','正名'),(239,'萧大侠','续玩笑'),(241,'梧州','提出广西调任'),(243,'患者吗','同音节备读'),(245,'副手','再提副职'),(247,'先享受','婉拒'),(249,'另外安排人','第一处结束答复'),(251,'去调研','此前校访等工作'),(253,'秘书','另议名额'),(255,'宁缺毋滥','拒绝增员'),
        (257,'基本名额','制度背景，四人是基准不是实有养子数'),(257,'侯视长','后文仍用此名'),(257,'王胖子王恺','明确收养人'),(257,'几个养子','多人指称'),(257,'王恺*','共同前两字加单星'),(257,'*','342位原符不动'),(257,'都挂了秘书衔','都字总括前文多人'),(257,'司凯德','与2844-R的斯凯德记作两处写法'),(257,'林列、随大林和纪箨雒','张随便的三位秘书，区别于王恺养子'),(257,'随大林一个','当前在册一人，对应253'),(259,'家政票','结束第一场'),(261,'组织局','地点和交谈对象变化'),(263,'萧主任','回指前一场'),(265,'敬谢不敏','再次婉拒'),(267,'简历','明朗劝说'),(269,'慕敏','讨论其他人选'),(269,'僚','内引沿013'),(271,'别的人选','第二处结束答复'),(273,'换了换题','改聊家事'),(275,'搭班子','情急时设想，不定为任命'),(277,'笑着附和','答复'),(279,'入场券','另赠票，转赴会'),(281,'啊','诧异收尾'),
        (283,'入场券','下一题才入场'),(965,'林列','同名出现'),(979,'林列','后文称谓'),(1007,'新的秘书','另一次提出增员，不改变255当时回答'),(1409,'纪箨雒','随大林与纪箨雒再见于同段'),(2477,'侯视长','办公厅大院，再见原名')]:
        if i not in a:continue
        line=origlines.get(i,a[i])
        j=line.index(key)+1
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-234 if 235<=i<=281 else '',j,why,sha(line),q['来源']])
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,x,y,reason in [
        (235,'事?','事？','疑问语气，半角与全角同用法'),
        (243,'患者吗','换这么','huan zhe ma 同音节。241问调任，243前谓刚任职数月，后接重要的职务。仅备读'),
        (251,'肘腋之患、干部','肘腋之患。干部','教育对策另起，停顿备选'),
        (253,'回复了笑面佛','恢复了笑面佛','神态复原，两写均可，仍按原字'),
        (257,'王恺*','王恺某','多人共用姓名前两字的编辑解读。可逐符读王恺星号。都不补入实际姓名'),
        (259,'看当然你的意思','当然看你的意思','紧接让其随时提出需要，试调语序，原句亦可作对话复起'),
        (263,'用家乡回应','用家乡话回应','261行明确家乡话，267换普通话'),
        (273,'换了换题','换了话题','转聊家事，279行明说另换话题，原句也可读作重叠动词'),
        (275,'格老子的的','格老子的','说话激动可重起，不删叠字')]:
        n=0;r=i-235
        j=a[i].index(x)+1
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'appointment-repeats':repeats,'appointment-events':sequence,'appointment-lines':lines,'appointment-readings':trials,'appointment-coverage':coverage,'appointment-punctuation':punctuation}
    if str(v)!='-':out.update({'appointment-receipts':receipts,'appointment-matches':overlap,'appointment-analog':analog})
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    q.add_argument('--wiki',type=Path);args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all,args.wiki).items():
        with Path(__file__).with_name(k+'-466.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='appointment-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
