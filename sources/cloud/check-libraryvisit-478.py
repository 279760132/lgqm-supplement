"""S0289-15。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-15'
BASE='759722f910c1526e676c515f711286f480a4716b'
FP='a8f0679b380db727c8146fdc34013bae60fc21976d46c972d5ac6ec25cdba404'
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
    prior={K,K+'-01',K+'-02',K+'-03',K+'-05',K+'-06',K+'-08',K+'-14',K+'-16',K+'-23',K+'-26',K+'-28',K+'-30'}
    keys=(K,'闲逛','张随便','胡清白','胡青白','精文组','王季明','这随便','冯译漫','任天堂案','苗力摩','符有家','芳草地图书馆','532528443','精神文明工作协调小组',FP[:12])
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
    relevant=[ann[0]]+[parts[z-1]for z in [1,3,7,14,15,16,19,25,27,29,30]]
    assert all(stamp(x)<stamp(y)for x,y in zip(relevant,relevant[1:]))
    for r,m in zip(relevant,['目录第31行','胡清白姓名异写','此前校访，推理小说','任天堂案名来历','前选，探视与交办','本选，访校至闭馆','前选，询问调查进度','另两处三星，保留待核','符有家被盯上','图书馆线索回述','符有家见于回信','符有家问答']):
        sequence.append([K,r['发文号'],r['楼层'],r['日期'],r['分区'],r['顺序'],r['分件名'],m,r['分件 SHA-256'],r['阅读地址']])
    assert [z['存本行']for z in rows('cloud/edits-013')if z['分件']=='15']==['1029','1065']
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源']]
    for n,(c,q,r)in enumerate(zip(ch,idx,parts),1):
        assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
        assert c['原分件SHA256']==r['分件 SHA-256']
        pick={1:K+'-01',2:K+'-02',6:K+'-06',7:K+'-06',8:K+'-08',9:K+'-08',10:K+'-08',23:K+'-23',24:K+'-23',25:K+'-23',3:K+'-03',4:K+'-03',5:K+'-05',14:K+'-14',15:B,16:K+'-16',17:K+'-16',26:K+'-26',27:K+'-26',28:K+'-28',29:K+'-28',30:K+'-30'}.get(n,'')
        if n in [1,2,5,14]:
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
        toc=[r for r in read(root/'chapters-478.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a=dict(enumerate(s.splitlines(),1017))
    pieces=[(folder/'001.txt').read_bytes()]
    c=ch[14]
    assert raw==pieces[0]and sha(raw)==FP==c['整理SHA256'] and len(raw)==9482 and len(norm(s))==2705
    assert len(toc)==1 and len(a)==91 and len(set(q for q in a.values()if q))==46
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert len(''.join(s.split()))==3141 and not re.search(r'[＊□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==54 and s.count('‘')==1 and s.count('*')==3
    assert not re.search('唱|乐队|歌|音乐|曲子|哼',s)
    assert list(toc[0].values())==[B,'1','闲逛 二','1','91','3141',FP,c['来源']]
    former=a.copy()
    assert a[1029].endswith('。”') and a[1065].startswith('“')
    former[1029]=a[1029][:-1]
    former[1065]='’'+a[1065]
    oldpiece=(chr(10).join(former.values())+chr(10)).encode()
    assert sha(oldpiece)==c['原分件SHA256']
    corrections=[['编号','母行','件行','行内首位','九辑','013校读','原行SHA256','013行SHA256','依据','来源']]
    for i,j,x,y,note in [(1029,181,'','”','下一段单独开引'),(1065,1,'’','','原行双引前孤立单引')]:
        assert former[i][:j-1]+y+former[i][j-1+len(x):]==a[i]
        corrections.append([B,i,i-1016,j,x,y,sha(former[i]),sha(a[i]),note,c['来源']])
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
    receipts=[['项目表','SHA256','题名及发文等检索命中数']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M
        assert b''.join(mother.splitlines(True)[1016:1107])==raw
        assert len(norm(b''.join(mother.splitlines(True)[:1016]).decode()))==33116
        assert norm(mother.decode())[33116:35821]==text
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
        assert len([q for q in a.values()if '任天堂案'in q])==1
        assert [k for k,q in a.items()if '***'in q]==[1045,1527,1535]
        assert '生活秘书'in a[1527]and '枕边人'in a[1535]
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    marks={
        35:('胡清白','早期称谓'),65:('胡青白','成员表异写'),127:('推理小','前文另次校访也想看推理书'),425:('任天堂','此前已说教主名'),991:('差点','此前本人说及险境'),1015:('茶水','前题喝茶离场'),
        1017:('芳草地','进入校方办公室'),1019:('别急','先安抚'),1021:('工作秘书','对方猜来意'),1023:('单良','对话'),1025:('胡清白','说明来客误会'),1027:('老老师','追问人员流失'),1029:('钱和权','胡清白解说，沿013闭引'),1031:('薅人','另起发言'),1033:('高级干部','进一步追问'),1035:('调研','质疑真实目的'),1037:('来干嘛','反问'),1039:('好好追','转入猜测恋情'),1041:('正事','否认'),1043:('公私兼顾','玩笑'),1045:('***','17至19位逐符读，案名已全，下半句三用老子'),1047:('内鬼','追问案情'),1049:('公私兼顾','回扣1043，离开办公室'),1051:('苗力摩','临时助手具名'),1053:('哪里开始','问调查安排'),1055:('专家','交由助手建议'),1057:('账房','第一站'),1059:('查查账','同意'),1061:('账册','见记录错漏'),1063:('裔凡','责问'),1065:('符有家','当事人解释，沿013去单引'),1067:('心知自己','此处与下段连读'),1069:('肯定看不出','上承1067，转述离场'),1071:('守卫','告别并答复保管'),1073:('监管','反思'),1075:('印刷厂','第二站无功，交代重点排查'),1077:('搜查令','交给助手，自行离场'),1079:('芳草地图书馆','转换场所'),1081:('苏格兰游戏','阅读时见熟人'),1083:('冯老师','问候'),1085:('冯译漫','答话'),1087:('自然哲学','所读书名'),1089:('看不太懂','回应'),1091:('笔记','留意记录'),1093:('笔记','询问规定'),1095:('摘抄','答复'),1097:('关闭','提醒闭馆'),1099:('王季明','来人身份'),1101:('快步','冯离场'),1103:('追女仔','回扣先前对话'),1105:('王老师','解释未尽'),1107:('闭馆','王离场，张随便被留下'),
        1109:('早饭','另起一日询问进度'),1111:('保密','未披露调查细节'),1115:('内鬼专家','同一助手称呼'),1527:('***','名位未明，另留待核'),1535:('***','名位未明，另留待核'),2035:('符有家','另案提及被监视'),2331:('图书馆','回述摘抄动机'),2399:('符有家','当事人书信提到职务'),2481:('符有家','另题才问处置'),2483:('家财罚没','另题作答，不能前移')}
    assert [i for i in range(1017,1108,2)if i not in marks]==[]
    assert a[1045][15:20]=='！***，'and a[1045][20:].count('老子')==3
    assert '任天堂案'in a[1045][:16]and '搜查证'in a[1045]
    assert a[1067].endswith('心知自己')and a[1069].startswith('肯定看不出啥来')
    for i,(key,why)in marks.items():
        if i not in a:continue
        line=a[i]
        j=line.index(key)+1
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-1016 if 1017<=i<=1107 else '',j,why,sha(line),q['来源']])
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,x,y,reason in [
        (1017,'I ballball you','I ballball you','开头已有求求你们，原文中英谐音并列，保留英文'),
        (1019,'开门将军','开门将军','形容进门即被将了一军，不替换为相近熟语'),
        (1029,'那个不比','哪个不比','反问，候读'),
        (1045,'***','***','明确逐符读三声星号，不补词，不删符'),
        (1047,'起来:“','起来：“','半角冒号后切换对白'),
        (1055,'看?','看？','问号全角试排'),
        (1075,'制造者','制造着','后接印刷品，疑助词'),
        (1075,'倒茶','倒查','同段交代排查，95与129行倒茶则在会面场景'),
        (1095,'能作，能作','能做，能做','承1093做笔记，同音'),
        (1099,'也也','也','疑叠字，亦可口语重起'),
        (1105,'规划民','归化民','同音，原文其他位置也有规划民，不统改')]:
        n=0;r=i-1017
        j=a[i].index(x)+1
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'libraryvisit-edits':corrections,'libraryvisit-repeats':repeats,'libraryvisit-events':sequence,'libraryvisit-lines':lines,'libraryvisit-readings':trials,'libraryvisit-coverage':coverage}
    if str(v)!='-':out.update({'libraryvisit-receipts':receipts})
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-478.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='libraryvisit-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
