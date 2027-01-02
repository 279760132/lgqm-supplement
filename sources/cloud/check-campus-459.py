"""S0289-03。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-03'
BASE='3266bb34b9ad3fcbdd825d27bc6d186333cf122e'
FP='f043af30f6bb5d73277db85c36cf066d1dc9275ddd4096a5f07ac9496638ce4f'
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
def build(v,p,stage=None,all_files=False):
    def old(f):return subprocess.check_output(['git','-C',str(p),'show',BASE+':'+f])
    def rows(f):return [z for z in parse(old('sources/'+f+'.csv'))if z['编号']==K]
    jobs={z['编号']:z for z in parse(old('production/list.csv'))}
    cat={z['编号']:z for z in parse(old('sources/cloud/catalog.csv'))}
    prior={K,K+'-01',K+'-02',K+'-06',K+'-08',K+'-23',K+'-26',K+'-28',K+'-30'}
    assert {k for k,r in jobs.items()if re.search('第一天|座谈会|精文组|张随便|苗力摩|冯译漫|冯依曼|何婧|王季明|黎汉魁|精神文明工作协调小组',r['作品'])}==prior|{'2596','F22-02'}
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
    relevant=[ann[0]]+parts[1:5]+parts[17:29]+[ann[1],parts[29]]
    assert all(stamp(x)<stamp(y)for x,y in zip(relevant,relevant[1:]))
    for r,m in zip(relevant,['目录7、9行及41、43、45行','前选，回临高','本选，初任与校园视察','本选，会议与散会走访','转办公厅谈话，257留核','教师家中出事','另起伤人疑点，留原位','现场初查','梁逸峰受伤','失踪线索及医院相遇','前选，陈洛遇刺','前选，三案并议','前选，搜捕收束','前选，买花与谈话起因','前选，询问及移交','书信前半','书信收尾，复核口供','作者另称本案完结','符有家处置与总结会']):
        sequence.append([K,r['发文号'],r['楼层'],r['日期'],r['分区'],r['顺序'],r['分件名'],m,r['分件 SHA-256'],r['阅读地址']])
    assert [(z['存本行'],z['依据'])for z in rows('cloud/edits-013')if z['分件']=='29']==[('2471','下一段段首闭引归位'),('2473','闭引归上段')]
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源']]
    for n,(c,q,r)in enumerate(zip(ch,idx,parts),1):
        assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
        assert c['原分件SHA256']==r['分件 SHA-256']
        pick={1:K+'-01',2:K+'-02',6:K+'-06',7:K+'-06',8:K+'-08',9:K+'-08',10:K+'-08',23:K+'-23',24:K+'-23',25:K+'-23',3:B,4:B,26:K+'-26',27:K+'-26',28:K+'-28',29:K+'-28',30:K+'-30'}.get(n,'')
        if n in [1,2]:
            assert sha(old('sources/cloud/text/'+pick+'/manuscript.txt'))==c['整理SHA256']
        coverage.append([K,n,c['题名'],q['发文号'],c['起行'],c['止行'],c['整理SHA256'],pick,'此前已选'if pick and pick!=B else '本批连选'if pick else '留母稿',c['来源']])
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
    assert [(z['分件'],z['存本行'])for z in rows('cloud/edits-013')if z['分件']in ('3','4','20','21','22')]==[('3','113'),('3','115'),('20','1545'),('20','1547')]
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章'
        toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
        assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='这随便'
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(root/'chapters-459.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a=dict(enumerate(s.splitlines(),91))
    pieces=[(folder/f'{n:03}.txt').read_bytes()for n in (1,2)]
    assert b''.join(pieces)==raw and sha(raw)==FP and len(raw)==17789 and len(norm(s))==5047
    assert len(toc)==2 and len(a)==143 and len(set(q for q in a.values()if q))==72
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert len(''.join(s.split()))==5888 and not re.search(r'[＊*□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==110 and s.count('‘')==9 and not re.search('唱|乐队|歌|音乐|曲子',s)
    punctuation=[['编号','母稿行','原楼行','首位','原字','013字','九辑原行SHA256','013行SHA256','来源']]
    origlines=a.copy()
    for j,(r,x)in enumerate(zip(toc,pieces),1):
        c=ch[1+j]
        y=x[:-1]if j==1 else x
        assert sha(y)==c['整理SHA256']
        assert list(r.values())==list(map(str,[B,j,c['题名'],(1,39)[j-1],(38,143)[j-1],(2694,3194)[j-1],sha(x),c['来源']]))
        assert len(''.join(x.decode().split()))==int(c['整理字符'])
        z=y.decode().splitlines(True)
        if j==1:
            for u,places in [(113,[33,79]),(115,[8])]:
                line=z[u-91]
                for col in places:
                    assert line[col-1]=='‘'
                    line=line[:col-1]+'’'+line[col:]
                origlines[u]=line.rstrip(chr(10))
                z[u-91]=line
                for col in places:punctuation.append([B,u,u-90,col,'’','‘',sha(origlines[u]),sha(a[u]),c['来源']])
        assert sha(''.join(z))==c['原分件SHA256']
    overlap=[['对读号','作品','作者','原序','题名','对读SHA256','本选归一起位','对读归一起位','最长同文','原址']]
    analog=[['母行','对读号','篇名','署名','位置','词','首位','版本SHA256','行SHA256','出处','作用']]
    links=[['编号','母行','原题序','原题','发文号','原楼行','首位','013行SHA256','关系','依据','来源']]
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
                assert k in ['S0289-06','S0289-08','S0289-23','S0289-26']
                assert shared in ('元老院精神文明工作协调小组办公室副主任专员正厅级张随便','元老院精神文明工作协调小组办公室副主任专员正')
                repeats.append([B,k,i,j,m,'张随便的职衔和姓名'if m==27 else '文天明与张随便职衔起首相同',sha(shared)])
    assert len(repeats)==31
    receipts=[['项目表','SHA256','相关条目数']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M
        assert b''.join(mother.splitlines(True)[90:233])==raw
        assert len(norm(b''.join(mother.splitlines(True)[:90]).decode()))==3927
        assert norm(mother.decode())[3927:8974]==text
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
            assert not any(k in t for k in (K,'第一天','张随便','精文组','精神文明工作协调小组','这随便','532523009','532524260','532521281','冯译漫','冯依曼','苗力摩','黎汉魁','丁玄处','随大林','梁逸峰','王季明','符有才',FP[:12],*[sha(x)[:12]for x in pieces]))
            hit=[r for r in csv.reader(io.StringIO(t))if re.search('座谈会|何婧',''.join(r))]if re.search('座谈会|何婧',t)else []
            assert len(hit)=={'底稿对照.csv':1,'逐集视频.csv':3}.get(file.name,0)
            if file.name=='逐集视频.csv':assert [(r[0],r[3])for r in hit]==[('1010','41'),('1010','48'),('2014','17')]
            elif hit:assert hit[0][0]=='2014' and hit[0][4]=='17'
            receipts.append([file.name,sha(file.read_bytes()),len(hit)])
        assert len(receipts)==8
        from difflib import SequenceMatcher
        ix,=v.glob('library/*总集/底稿索引.csv')
        def ref(k,j):
            z,=[r for r in read(ix)if r['卷号']==k and r['原序']==j]
            b=(ix.parent/z['文件']).read_bytes()
            assert sha(b)==z['SHA256']
            return z,b
        for k,j in [('1010','0041'),('1010','0048'),('2014','17'),('2596','1'),('2596','现选'),('F22-02','现选')]:
            if j=='现选':
                z=cat[k];b=old('sources/cloud/text/'+k+'/manuscript.txt')
                assert sha(b)==z['存本SHA256']
            else:
                z,b=ref(k,j)
            m=SequenceMatcher(None,text,norm(b.decode()),autojunk=False).find_longest_match()
            assert m.size<15
            overlap.append([k,z['作品'],z.get('作者')or z['署名'],j,z.get('篇名','全篇'),sha(b),m.a+1,m.b+1,m.size,z['来源']])
        for i,k,j,l,word,why in [(115,'2738','未完支线',251,'没溜','评人不靠谱的形容词，语义近例'),(143,'2463','1',867,'报菜名','说明相声贯口'),(143,'1010','0182',69,'报菜名','连说如相声的比喻'),(143,'2002','17',523,'报菜名','列举式语速比喻'),(207,'2308','1',2215,'撒了一地','文件散落，同类场景，不能据此改为地')]:
            if k=='2738':
                g,=v.glob('library/*续校/*/2738 */04 未完支线.txt')
                b=g.read_bytes()
                assert sha(b)=='bbb4ce5750a55ddca62a703dcb22e056956f007bdf709271c4458c283489ac3e'
                z=cat[k]
            else:z,b=ref(k,j)
            ln=b.decode().splitlines()[l-1]
            analog.append([i,k,z['作品'],z.get('作者')or z['署名'],str(j)+' 第'+str(l)+'行',word,ln.index(word)+1,sha(b),sha(ln),z['来源'],why])
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    for i,key,why in [
        (65,'赵慢熊','此前署名用字'),(89,'随大林','前题止于回程的称呼笑谈'),(91,'走马上任','新任到岗'),(93,'玄处','与丁玄处相遇'),(95,'解广髡','戏称，243行再见'),(97,'解迩仁','丁玄处按名字回应'),(99,'早慢熊','65及1935异写'),(101,'解迩仁','答话继续'),(107,'芳草地','校访缘起'),(109,'兼职教师','交代旧职'),(111,'何婧','介绍校内教师'),(113,'标语','纠标语，内引校正两处'),(115,'没流','语序和口语备读，内引校正一处'),(119,'何老师','交办改正'),(123,'重新写','解决办法'),(125,'如蒙大赦','工作人员散去'),(127,'图书馆','首次视察收尾'),
        (129,'四位老师','另起会议，人数'),(133,'王季明','首位发言'),(139,'进修','回应建议'),(143,'符有才','教务处干事发言'),(143,'抱蔡明','密集并列后的谐音'),(149,'何婧','第三位发言'),(155,'集体培训','回应'),(159,'半页','潜入办公室'),(165,'黎汉魁','体育老师发言'),(177,'天赋异禀','发言转轻松'),(179,'座谈会结束','明确散会'),(185,'多人','会后说出顾虑'),(193,'符老师','家庭处境'),(201,'黎老师','校园矛盾'),(205,'干部','走访感受'),(207,'撒了一点','作业本散落，末字照留'),(209,'蹲下去','收拾动作'),(211,'水莲花','诗句化用，叙述无引唱'),(213,'冯译漫','何婧介绍人名'),(217,'冯依曼','张随便以异音提问'),(219,'冯元老','本人回应'),(221,'冷笑话','明提玩笑'),(223,'跑走了','当面交谈结束'),(229,'教师资格证','补叙经历'),(231,'不用陪','辞别何婧'),(233,'单身','自嘲收尾'),
        (235,'萧子山','转办公厅'),(241,'梧州','另议调任'),(243,'解广髡','开涮和过去几个月均有说明'),(257,'*','余题占位不动'),(335,'冯译漫','叙述再次用此字'),(1575,'碎了一地','同作数量短语参照，非同句'),(1935,'赵慢熊','列名与99行对照'),(2301,'称呼','同一人物回顾见面'),(2347,'冯诺依曼','明示名字联想')]:
        if i not in a:continue
        line=origlines.get(i,a[i])
        j=line.index(key)+1
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-90 if 91<=i<=233 else '',j,why,sha(line),q['来源']])
    if str(v)!='-':
        for i,key,g,why in [
            (1351,'被打劫','王季明','此前报信，不能作最终案情'),(1363,'任天堂','小册子','此前已见线索'),(1543,'调查许可','王季明','交代取得调查许可、到住所'),(1545,'熟人作案','王季明','勘查推测，末补闭引'),(1547,'没有打斗痕迹','王季明','推测四个来访者，末补闭引'),(1579,'走出了房间','王季明','离开现场'),(1597,'符有家','符家','初访邻居线索'),(1609,'符有家','符家','未明说'),(1617,'首长','交界','呼唤者下一题揭晓'),(1619,'梁逸峰','交界','接上一题，招呼登楼'),(1629,'梁逸峰','梁逸峰','到房间'),(1693,'挥刀','梁逸峰','遇刺'),(1695,'追','梁逸峰','追捕两人'),(1701,'自裁','梁逸峰','追捕结果为转述'),(1709,'暂时救回','梁逸峰','伤者仅暂获救'),(1711,'沉思','交界','遇袭暂歇，未查明缘由'),(1713,'早餐','交界','下题先读内参'),(1753,'小册子','小册子','两人两案的联系暂限于册子'),(1765,'铁厂','失踪者','两人的职业'),(1769,'消失','失踪者','排查牵出第三人，尚在寻找'),(1771,'抓活','失踪者','目标仍未完成'),(1779,'王季明','王季明','再访病房'),(1803,'背影','王季明','护理者离开'),(1805,'老张','交界','呼语待下题'),(1807,'体检','交界','接前题医院相遇'),(1811,'陈洛','交界','说话者身份'),(1919,'一路升级','三案','三次事件相联'),(1921,'在逃','失踪者','尚有一人在逃'),(1939,'第一起','王季明','下一步合议'),(1941,'第二起','梁逸峰','下一步合议'),(1943,'第三起','三案','陈洛遇刺'),(1949,'假设','失踪者','总人数不确定'),(2041,'符有家','符家','搜捕向前题邻居住处推进'),(2113,'部分了结','三案','明确处置限度'),(2443,'认错人','梁逸峰','后文解释误认目标')]:
            q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
            links.append([K,i,q['顺序'],q['题名'],q['发文号或分区'],i-int(q['起行'])+1,a[i].index(key)+1,sha(a[i]),g,why,q['来源']])
        for num in (20,21,22):
            c=ch[num-1]
            words=allparts[num-1].decode().splitlines(True)
            if num==20:
                for m in (2,4):
                    assert words[m].endswith('”\n')
                    words[m]=words[m][:-2]+'\n'
            assert sha(''.join(words))==c['原分件SHA256']
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,x,y,reason in [
        (93,'抬起来头','抬起头来','按听声转头动作试调语序'),
        (99,'早慢熊','赵慢熊','65行与1935行均用赵，见所列同伴。不改源字'),
        (99,'做一路做到','一路做到','口语复起，供停顿参考'),
        (111,'整个校园除只有','整个校园只有','句中已有只有，可在除处稍顿重起'),
        (115,'以没流和','以没溜，和','以表缘由，和领比较对象。2738有口语近例，用于性格描写，未核到同句异本'),
        (143,'主动来头','主动来投','前承元老院起势，后叙任职'),
        (143,'抱蔡明','报菜名','同音，紧接多组成语，三部异作有类似说法，亦可能故意谐写'),
        (159,'进来我们','近来我们','后接已发生好几起，取近期义'),
        (159,'半页爬进','半夜爬进','谐音与窃卷情景，未取他本'),
        (165,'干干累坏','干累坏','两干也可作口语重起'),
        (173,'开始不同的课程','开设不同的课程','下文讨论按人区分课程，也可按开始理解'),
        (193,'一个正和女老师','一个女老师','婚事未成，语序疑失，保留原句，不推断正和的确切用法'),
        (207,'没注意的到','没注意到','动补结构，原句有的'),
        (207,'撒了一点','撒了一地','209蹲下捡拾，1575同篇碎了一地，2308有文件撒了一地。亦可按少量读，保留点')]:
        n=int(i>=129);r=i-(91,129)[n]
        j=a[i].index(x)+1
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'campus-repeats':repeats,'campus-events':sequence,'campus-lines':lines,'campus-readings':trials,'campus-coverage':coverage,'campus-punctuation':punctuation}
    if str(v)!='-':out.update({'campus-receipts':receipts,'campus-matches':overlap,'campus-analog':analog,'campus-links':links})
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-459.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='campus-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
