"""S0289-30。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-30'
BASE='40d3e3355eb2d8581ada6fda0746bc7c1173ce67'
FP='eab650113e8977561b34ebedfd7beab59c580589502b373e1852b781b490ea58'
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
    prior={K,K+'-01',K+'-02',K+'-06',K+'-08',K+'-28'}
    assert {k for k,r in jobs.items()if re.search('丁玄处|李亚阳|侯视长|推普办|反邪教办|宣传审查委员会|中央出版审查办|符有家|精文组|张随便|精神文明工作协调小组|冯译漫|梁逸峰',r['作品'])}==prior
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
    def stamp(r):return tuple(int(x)for x in re.findall(r'\d+',r['日期']))
    assert stamp(parts[27])<stamp(parts[28])<stamp(ann[1])<stamp(parts[29])
    assert ann[1]['楼层']=='75'and ann[1]['署名']=='这随便'
    assert ann[1]['分件 SHA-256']==sha('感谢资瓷，这个案子算是完结了\n')
    sequence=[['编号','发文号','楼层','时间','分区','顺序','名称','作用','九辑分件SHA256','来源']]
    for r,m in zip([ann[0],parts[26],parts[27],parts[28],ann[1],parts[29]],['目录57、59及61行','前题末三人同行','送信、自述前部','续信及口供核案','第1行作者确认案件完结，留附录','本题会议、处置及挂牌']):
        sequence.append([K,r['发文号'],r['楼层'],r['日期'],r['分区'],r['顺序'],r['分件名'],m,r['分件 SHA-256'],r['阅读地址']])
    assert [(z['存本行'],z['依据'])for z in rows('cloud/edits-013')if z['分件']=='29']==[('2471','下一段段首闭引归位'),('2473','闭引归上段')]
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源']]
    for n,(c,q,r)in enumerate(zip(ch,idx,parts),1):
        assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
        assert c['原分件SHA256']==r['分件 SHA-256']
        pick={1:K+'-01',2:K+'-02',6:K+'-06',7:K+'-06',8:K+'-08',9:K+'-08',10:K+'-08',28:K+'-28',29:K+'-28',30:B}.get(n,'')
        if n in [1,2]:
            assert sha(old('sources/cloud/text/'+pick+'/manuscript.txt'))==c['整理SHA256']
        coverage.append([K,n,c['题名'],q['发文号'],c['起行'],c['止行'],c['整理SHA256'],pick,'此前已选'if pick and pick!=B else '本批整题'if pick else '留母稿',c['来源']])
    prev=old('sources/cloud/text/S0289-06/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:51],prev[52:])]==[c['整理SHA256']for c in ch[5:7]]
    assert prev[51]==b'\n'
    prev=old('sources/cloud/text/S0289-08/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:101],prev[102:169],prev[170:])]==[c['整理SHA256']for c in ch[7:10]]
    assert prev[101]==prev[169]==b'\n'
    prev=old('sources/cloud/text/S0289-28/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:33],prev[34:])]==[c['整理SHA256']for c in ch[27:29]]and prev[33]==b'\n'
    assert not [z for z in rows('cloud/edits-013')if z['分件']=='30']
    assert {k for k,r in jobs.items()if '总结'in r['作品']}=={'2928','S0945'}
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章'
        toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
        assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='这随便'
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(root/'chapters-447.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a={i:t for i,t in enumerate(s.splitlines(),2475)}
    pieces=[(folder/f'{n:03}.txt').read_bytes()for n in (1,)]
    assert b''.join(pieces)==raw and sha(raw)==FP and len(raw)==6776 and len(norm(s))==1950
    assert len(toc)==1 and len(a)==53 and len(set(q for q in a.values()if q))==27
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert len(''.join(s.split()))==2241 and not re.search(r'[＊*□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==32 and not re.search('唱|乐队|歌|音乐|曲子',s)
    q=ch[29]
    assert sha(raw)==q['整理SHA256']==q['原分件SHA256']
    assert list(toc[0].values())==list(map(str,[B,1,q['题名'],1,53,q['整理字符'],FP,q['来源']]))
    overlap=[['对读号','范围','对读SHA256','本选归一起位','对读归一起位','最长同文','判据']]
    from difflib import SequenceMatcher
    other=old('sources/cloud/text/S0254/manuscript.txt')
    sub=old('sources/cloud/text/S0254/chapters/011.txt')
    assert sha(other)==cat['S0254']['存本SHA256']and sub==b''.join(other.splitlines(True)[1871:1884])
    ref,=[r for r in parse(old('sources/collection-5-parts.csv'))if r['编号']=='S0254' and r['发文号']=='532560586']
    assert ref['署名']=='东门吹雨'and ref['楼层']=='71'and ref['日期']=='2024-1-9 04:43:38'
    assert sha(sub)=='bfd4160a66fc7b88937d4905ba3b6d307cf726210c9e1a5b1b1f74c4d8dce4b7' and ref['阅读地址'].endswith('#pid532560586')
    z=norm(other.decode());m=SequenceMatcher(None,norm(s),z,autojunk=False).find_longest_match()
    assert (m.a,m.b,m.size)==(155,46675,19)
    quote='一边大声说“我是来开会的，你们要干什么？”一边'
    assert norm(quote)==norm(s)[155:174]
    assert '被他们制服'in sub.decode().splitlines()[6] and '撤销山东站'in sub.decode().splitlines()[8]
    assert '进了会议室'in a[2489]and '王洛宾'in a[2489]
    cross=[['编号','发文号','日期','合稿行','分件行','行内原形首位','全稿归一偏移（从0起）','重合字数','同文归一SHA256','行SHA256','分件SHA256','合稿SHA256','来源']]
    for no,pid,d,lno,src,ln,j,offset,b,full,url in [
        (B,'532541316',parts[29]['日期'],3,a[2477],3,108,m.a,raw,raw,parts[29]['阅读地址']),
        ('S0254','532560586',ref['日期'],1878,sub.decode().splitlines()[6],7,104,m.b,sub,other,ref['阅读地址'])]:
        assert src.startswith(quote,j-1)
        assert norm(full.decode()).index(norm(quote))==offset
        cross.append([no,pid,d,lno,ln,j,offset,19,sha(norm(quote)),sha(src),sha(b),sha(full),url])
    receipts=[['项目表','SHA256','相关条目数']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M and b''.join(mother.splitlines(True)[2474:2527])==raw
        assert len(norm(b''.join(mother.splitlines(True)[:2474]).decode()))==73861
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
                assert [t.decode().splitlines()[r]for r in (56,58,60)]==[z['目录题名']for z in idx[27:]]
            else:assert t.decode().splitlines()==['感谢资瓷，这个案子算是完结了']
        for file in sorted((v/'records/audio').glob('*')):
            if file.suffix not in ('.csv','.json'):continue
            t=file.read_text(encoding='utf-8-sig')
            if file.suffix=='.json':t=json.dumps(json.loads(t),ensure_ascii=False)
            assert not any(k in t for k in ('张随便','精文组','精神文明工作协调小组','这随便','532541316','532540363','532521281','侯视长','李亚阳','丁玄处','推普办','反邪教办','中央出版审查办','符有家',FP[:12]))
            if file.name in ('八部制作清单.csv','八部备份核验.csv'):
                z,=[z for z in read(file)if '总结'in z['分集名']]
                assert z['书名']=='人到中年' and (z.get('分集')or z.get('集号'))=='78'and z['分集名']=='第七十八节 三人会议---1636的总结'
                if '底稿SHA256' in z:proof=z['底稿SHA256']
            else:assert '总结' not in t
            receipts.append([file.name,sha(file.read_bytes()),0])
        assert len(receipts)==8
        from difflib import SequenceMatcher
        inv={x[1]:v/'library'/n for n,x in json.loads((v/'inventory/library.json').read_text()).items()if n.endswith('.txt')and x[2]=='plain'}
        def match(k,title,d,notes):
            m=SequenceMatcher(None,norm(s),norm(d.decode()),autojunk=False).find_longest_match()
            assert m.size<10
            overlap.append([k,title,sha(d),m.a+1,m.b+1,m.size,notes])
        assert proof=='1426a66676eb3d1e17576eedf78f559f80eb83262aa2c15ab7be131c6e10ed20'
        b=inv[proof].read_bytes()
        assert sha(b)==proof
        match('2148','人到中年全稿',b,'项目第78集题名含总结')
        assert b.decode().splitlines()[4898]=='第七十八节 三人会议---1636的总结'
        assert b.decode().splitlines()[4964].startswith('第七十九节')
        match('2148','第78节，原稿4899至4964行',b''.join(b.splitlines(True)[4898:4964]),'该集单独核验')
        for k,file in [('2928',inv[cat['2928']['存本SHA256']]),('S0945',v/'cloud/329/S0945/00 存本.txt')]:
            b=file.read_bytes()
            assert sha(b)==cat[k]['存本SHA256']
            match(k,cat[k]['作品'],b,'项目书名含总结')
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    for i,key,why in [
        (15,'为人民服务','题字由来，已选第1题'),(65,'丁丁','办公室主任，勿与丁玄处归并'),(91,'丁丁主任','办公室分置及称谓'),(115,'为人民服务','同题字，前文标点争执'),(257,'侯视长','秘书姓名明写'),(331,'自由','同篇可见规范用字'),(397,'参加','同篇活动动词'),(605,'参加','婚宴用例'),(2383,'一但','同篇条件语句同写法，已选28题'),(2461,'蒸包局','上层交另查，已选29题'),(2473,'王季明','上题以写信者收束'),
        (2475,'总结会','会议地点、人员与召集'),(2475,'参家','对照397、605'),(2477,'侯视长','按秘书姓名读'),(2477,'参会证明','警卫阻拦'),(2479,'不请自来','以听闻通知和未获邀请两视角并列'),(2479,'情况报告','交代此前已完之案'),(2481,'符有家','问及涉案者'),(2483,'苦役终身','处置结果'),(2483,'东要求','备读，来信内容'),(2485,'继续追查','后续交办'),(2487,'远地方的','备读，方位次序'),(2487,'李亚阳','劝阻并要求通报'),(2487,'王洛宾','亲自出面'),(2489,'进了会议室','入席'),(2491,'三个建议','命名、个人信息及语录'),(2493,'政策','质问实施'),(2495,'一但','与2383同形'),(2499,'为人民服务','提议撤题字'),(2501,'不用改','反提议'),(2503,'宣传审查委员会','办事建议阶段的名称'),(2505,'出版物','讨论出版审查'),(2507,'天文数字','经费异议'),(2509,'一步步来','提出试点'),(2511,'出版滋油','保留非常规谐写'),(2511,'丁丁','表决意见'),(2513,'人人平等','平等倡议'),(2515,'更平等','人物戏谑回应'),(2517,'推普办','增设机构'),(2517,'董薇薇','话中改口保留'),(2517,'反邪教','职责交办'),(2517,'团结胜利','议事收束'),(2519,'三块牌子','挂牌落实，名称不改作提议名'),(2521,'职责','工作量预期'),(2523,'权力在手','对人员流动的担心'),(2525,'多做点事','回答担心'),(2527,'暂时完结','作者结语，保留暂时二字')]:
        if i not in a:continue
        z=a[i];j=z.index(key)+1
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        assert z.startswith(key,j-1)
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-2474 if 2475<=i<=2527 else '',j,why,sha(z),q['来源']])
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,x,y,reason in [
        (2475,'参家','参加','同音，397、605有参加活动用例'),
        (2483,'东要求','要求','表示按来信办事，疑东西与要求叠用，另有异读，原件始终保留'),
        (2483,'东要求','东西','备选。与要求异义，不据任一读法改字'),
        (2487,'五六步远地方的','五六步远的地方','定语助词后置，依2477门口外和2489入席前的位置关系理解，不添地点名'),
        (2487,'身旁；“','身旁。“','人物转入直接发言，分号处作一句停顿'),
        (2495,'一但','一旦','条件句，2383亦作一但，同音'),
        (2495,'有要是','要是','句头口语重起，可按原字先停再说，去有只供对照'),
        (2499,'的的','的','同形相邻，亦可作发言时的重说，原字保留'),
        (2505,'补充到','补充道','人物接续报告，同音'),
        (2509,'来吧先','来吧，先','按提议的步骤分读'),
        (2509,'试试点','试点','两词近接，按口头重复原样读，删除仅备校'),
        (2511,'出版滋油','出版自由','同篇331有自由。仅释义，正文保留滋油，读zī yóu，不改为zì yóu'),
        (2517,'杜雯……啊不','杜雯……啊，不','原话改口，保留前一个姓名')]:
        n=0;r=i-2475
        j=a[i].index(x)+1
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'council-cross':cross,'council-events':sequence,'council-lines':lines,'council-readings':trials,'council-coverage':coverage}
    if str(v)!='-':out.update({'council-receipts':receipts,'council-matches':overlap})
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-447.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='council-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
