"""S0289-26。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-26'
BASE='6eb183bd194306003f322bfa3f73605bb97573d0'
FP='e9d37ad5de62a7116ba9fb6709f2ab1e7ceb1945b99cb228ad6fc71534a11eaf'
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
    prior={K,K+'-01',K+'-02',K+'-06',K+'-08',K+'-23',K+'-28',K+'-30'}
    assert {k for k,r in jobs.items()if re.search('坦白|张随便|冯译漫|苗力摩|精文组|精神文明工作协调小组|袁子光|黎汉魁',r['作品'])}==prior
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
    def stamp(r):return tuple(int(x)for x in re.findall(r'\d+',r['日期']))
    assert stamp(parts[27])<stamp(parts[28])<stamp(ann[1])<stamp(parts[29])
    assert ann[1]['楼层']=='75'and ann[1]['署名']=='这随便'
    assert ann[1]['分件 SHA-256']==sha('感谢资瓷，这个案子算是完结了\n')
    sequence=[['编号','发文号','楼层','时间','分区','顺序','名称','作用','九辑分件SHA256','来源']]
    relevant=[ann[0]]+parts[17:29]+[ann[1],parts[29]]
    assert all(stamp(x)<stamp(y)for x,y in zip(relevant,relevant[1:]))
    for r,m in zip(relevant,['目录53、55行','教师家中出事','另起伤人疑点，留原位','现场初查','梁逸峰受伤','失踪线索及医院相遇','前选，陈洛遇刺','前选，三案并议','前选，搜捕收束','本选，买花与谈话起因','本选，询问及移交','书信前半','书信收尾，复核口供','作者另称本案完结','符有家处置与总结会']):
        sequence.append([K,r['发文号'],r['楼层'],r['日期'],r['分区'],r['顺序'],r['分件名'],m,r['分件 SHA-256'],r['阅读地址']])
    assert [(z['存本行'],z['依据'])for z in rows('cloud/edits-013')if z['分件']=='29']==[('2471','下一段段首闭引归位'),('2473','闭引归上段')]
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源']]
    for n,(c,q,r)in enumerate(zip(ch,idx,parts),1):
        assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
        assert c['原分件SHA256']==r['分件 SHA-256']
        pick={1:K+'-01',2:K+'-02',6:K+'-06',7:K+'-06',8:K+'-08',9:K+'-08',10:K+'-08',23:K+'-23',24:K+'-23',25:K+'-23',26:B,27:B,28:K+'-28',29:K+'-28',30:K+'-30'}.get(n,'')
        if n in [1,2]:
            assert sha(old('sources/cloud/text/'+pick+'/manuscript.txt'))==c['整理SHA256']
        coverage.append([K,n,c['题名'],q['发文号'],c['起行'],c['止行'],c['整理SHA256'],pick,'此前已选'if pick and pick!=B else '本批坦白上下'if pick else '留母稿',c['来源']])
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
    assert [(z['分件'],z['存本行'])for z in rows('cloud/edits-013')if z['分件']in ('26','27')]==[('27',str(i))for i in (2305,2329,2343)]
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章'
        toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
        assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='这随便'
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(root/'chapters-455.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a=dict(enumerate(s.splitlines(),2131))
    pieces=[(folder/f'{n:03}.txt').read_bytes()for n in (1,2)]
    assert b''.join(pieces)==raw and sha(raw)==FP and len(raw)==19020 and len(norm(s))==5282
    assert len(toc)==2 and len(a)==231 and len(set(q for q in a.values()if q))==116
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert len(''.join(s.split()))==6263 and not re.search(r'[＊*□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==135 and not re.search('唱|乐队|歌|音乐|曲子',s)
    assert a[2155].startswith('张随便哼着')and len(a[2155])==154
    assert sum(bool(a[z]) for z in range(2131,2156))==13 and len(norm('\n'.join(a[z] for z in range(2131,2155))))==554
    for j,(r,x)in enumerate(zip(toc,pieces),1):
        c=ch[24+j]
        y=x[:-1]if j==1 else x
        assert sha(y)==('ec4d13ee59171de4b586fdb35677f9743089be2e6671c965a0fc15e91a6c00ae'if j==1 else c['整理SHA256'])
        assert list(r.values())==list(map(str,[B,j,c['题名'],(1,83)[j-1],(82,231)[j-1],(2420,3843)[j-1],sha(x),c['来源']]))
        assert len(''.join(x.decode().split()))==int(c['整理字符'])-(34 if j==1 else 0)
        if j==2:
            z=y.decode().splitlines(True)
            for u in (2305,2329,2343):
                t=u-2213
                assert z[t].endswith('”\n')
                z[t]=z[t][:-2]+'\n'
            assert sha(''.join(z))==c['原分件SHA256']
    overlap=[['对读号','作品','作者','原序','题名','对读SHA256','本选归一起位','对读归一起位','最长同文','原址']]
    cut=[['母号','题序','发文号','母行','原楼行','非空段','独立引唱含引号','叙事保留','原行SHA256','原位SHA256','叙事SHA256','母归一偏移0基','过引唱后偏移0基','原分件SHA256','来源']]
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
                assert k in ['S0289-06','S0289-08','S0289-23']
                assert shared in ('我们的元老院精神文明工作协调小组办公室副主任专员正厅级张随便','的元老院精神文明工作协调小组办公室副主任专员正厅级张随便','元老院精神文明工作协调小组办公室副主任专员正厅级张随便')
                repeats.append([B,k,i,j,m,'张随便的职衔和姓名',sha(shared)])
    assert len(repeats)==17
    receipts=[['项目表','SHA256','相关条目数']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M
        seg=mother.decode().splitlines(True)[2130:2361]
        line=seg[24].rstrip('\n')
        assert len(line)==188 and sha(line)=='385a6a30287c9062f68476aec57752dbdb0d72c8ce8bf2b9fb15ab078965c786'
        assert line.startswith('“') and line.index('”')==33
        assert sha(line[:34])=='83146debbbb7dd4a0f49d76e74e8dc28ac0c8080139fac69b8c9c8a622fef7f3'
        assert len(norm(line[:34]))==28 and line[34:]==a[2155]
        cut.append([K,26,parts[25]['发文号'],2155,25,13,'1–34','35–188',sha(line),sha(line[:34]),sha(a[2155]),62992,63020,ch[25]['原分件SHA256'],ch[25]['来源']])
        seg[24]=seg[24][34:]
        assert ''.join(seg).encode()==raw
        clean=norm(mother.decode())
        assert clean[62438:62992]+clean[63020:67748]==text
        assert len(norm(b''.join(mother.splitlines(True)[:2130]).decode()))==62438
        a=dict(enumerate(mother.decode().splitlines(),1))
        a[2155]=a[2155][34:]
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
                assert [t.decode().splitlines()[r]for r in (46,48,50,52,54)]==[z['目录题名']for z in idx[22:27]]
            else:assert t.decode().splitlines()==['感谢资瓷，这个案子算是完结了']
        base=v/'records/audio'
        for file in sorted(base.glob('*')):
            if file.suffix not in ('.csv','.json'):continue
            t=file.read_text(encoding='utf-8-sig')
            if file.suffix=='.json':t=json.dumps(json.loads(t),ensure_ascii=False)
            assert not any(k in t for k in (K,'张随便','精文组','精神文明工作协调小组','这随便','532536013','532536191','532521281','冯译漫','苗力摩','黎汉魁','袁子光',FP[:12],*[sha(x)[:12]for x in pieces]))
            hit=[r for r in csv.reader(io.StringIO(t))if '坦白'in ''.join(r)]if '坦白'in t else []
            assert len(hit)==(2 if file.name in ('底稿对照.csv','逐集视频.csv')else 0)
            assert all(r[:2]==['2026','李洛由梦游澳洲']for r in hit)
            if file.name=='逐集视频.csv':assert [r[3]for r in hit]==['68','75']
            receipts.append([file.name,sha(file.read_bytes()),len(hit)])
        assert len(receipts)==8
        from difflib import SequenceMatcher
        ix,=v.glob('library/*总集/底稿索引.csv')
        for j in ('68','75'):
            z,=[r for r in read(ix)if r['卷号']=='2026'and r['原序']==j]
            q,=[r for r in read(base/'底稿对照.csv')if r['卷号']=='2026'and r['原序']==j]
            b=(ix.parent/z['文件']).read_bytes()
            assert sha(b)==z['SHA256']==q['SHA256']and z['篇名']==q['标题']
            m=SequenceMatcher(None,text,norm(b.decode()),autojunk=False).find_longest_match()
            assert m.size<15
            overlap.append(['2026',z['作品'],z['作者'],j,z['篇名'],sha(b),m.a+1,m.b+1,m.size,z['来源']])
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    for i,key,why in [
        (2113,'部分了结','前题仅收搜捕'),(2123,'卖花','花的引子归前选'),(2129,'乱说','前选最后回应'),
        (2131,'卖花','续卖花，开原题'),(2133,'何老师','托何老师代约'),(2135,'表白','买花动机'),(2137,'一大束花','买花'),(2147,'精文组','与下一段职衔对读'),(2149,'一时邢台','疑谐音，未改字'),
        (2155,'张随便哼着','此行仅核所留叙述，原楼25行即第13个非空段，原首位为35'),(2155,'拿起花束','具体动作照留，此行坐标从所留叙述起算'),(2159,'袁子光','同事出场'),(2169,'清场','约谈准备'),(2171,'嘴皮子','叙述口头练习，区分2155'),(2185,'冯译漫','约谈对象'),(2195,'耳环','相貌描写'),(2203,'重要','谈话缘由'),(2211,'走远','旁人离开'),
        (2213,'重新关上门','接前件'),(2217,'送你的','花束照应'),(2225,'留在临高','试探意愿'),(2251,'派你','问及来处'),(2261,'小看','对话推进'),(2275,'不用回答','停止追问'),(2277,'收尾','现场处置'),(2281,'走吧','转入交接'),(2297,'冯诺','提及冯诺元老'),(2301,'称呼','人名解释'),(2305,'默默无闻','013补闭引'),(2315,'包裹','线索'),(2325,'蒸包局','移交'),(2329,'嗓子','013补闭引'),(2331,'潜伏','核查目标'),(2335,'捣毁','案件结果'),(2337,'河源街','地点说明'),(2343,'书店','013补闭引'),(2345,'怀疑','说明发现过程'),(2347,'冯诺依曼','人名谐写'),(2355,'首长','说明处置'),(2357,'蒸包局','后续权限'),(2359,'我相信','回应'),(2361,'三人','离场为本题收束'),
        (2363,'三人','自白上承三人，转另案'),(2365,'内鬼','另议关联'),(2375,'一封信','引出新证物'),(2379,'王老师','换核查对象'),(2383,'张首长','书信起首'),(2405,'冯译漫','来信提及'),(2417,'赶紧','同句式疑字'),(2459,'冯译漫','问及关联'),(2461,'目前','答复限于当前掌握情况'),(2473,'王季明','后案收束')]:
        if i not in a:continue
        line=a[i]
        if i in (2305,2329,2343):line=line[:-1]
        j=line.index(key)+1
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-2130 if 2131<=i<=2361 else '',j,why,sha(line),q['来源']])
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,x,y,reason in [
        (2149,'一时邢台','意识形态','与精文组职责和同音节对读，亦可能刻意谐写，保留原字'),
        (2155,'做者的准备','做着准备','叙述在准备会面，也可作做准备。位置自叙述首字计'),
        (2155,'想想都些','想想都有些','程度补语前疑脱有，位置自叙述首字计'),
        (2169,'开始明显','可是明显','承接上文的转折备读，若作时间起点则保留原读'),
        (2179,'进来屋','进了屋','进门动作，原作亦可作口语'),
        (2195,'别样的赶紧','别样的感觉','描述观感。2417有同构疑字，未得别本'),
        (2313,'隐藏地','隐藏得','若引出程度补语，读轻声de'),
        (2329,'亲了亲嗓子','清了清嗓子','说话前动作，音近，未据新版本改字')]:
        n=int(i>=2213);r=i-(2131,2213)[n]
        j=a[i].index(x)+1
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'briefing-repeats':repeats,'briefing-events':sequence,'briefing-lines':lines,'briefing-readings':trials,'briefing-coverage':coverage}
    if str(v)!='-':out.update({'briefing-receipts':receipts,'briefing-matches':overlap,'briefing-cut':cut})
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-455.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='briefing-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
