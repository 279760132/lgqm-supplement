"""S0289-28。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-28'
BASE='4f8a75f347d01a30c3c3fed28d17d0a7892f8a67'
FP='dac3257123780521fce8ff9a41e335f7703fa48a6b756074092e3f56422d324f'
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
    prior={K,K+'-01',K+'-02',K+'-06',K+'-08'}
    assert {k for k,r in jobs.items()if re.search('自白|王季明|随大林|符有家|精文组|张随便|精神文明工作协调小组|冯译漫|梁逸峰',r['作品'])}==prior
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
    for r,m in zip([ann[0],parts[26],parts[27],parts[28],ann[1],parts[29]],['目录57、59行','前题末三人同行','送信、自述前部','续信及口供核案','第1行作者确认案件完结，留附录','后题会议、刑罚及另案方向']):
        sequence.append([K,r['发文号'],r['楼层'],r['日期'],r['分区'],r['顺序'],r['分件名'],m,r['分件 SHA-256'],r['阅读地址']])
    assert [(z['存本行'],z['依据'])for z in rows('cloud/edits-013')if z['分件']=='29']==[('2471','下一段段首闭引归位'),('2473','闭引归上段')]
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源']]
    for n,(c,q,r)in enumerate(zip(ch,idx,parts),1):
        assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
        assert c['原分件SHA256']==r['分件 SHA-256']
        pick={1:K+'-01',2:K+'-02',6:K+'-06',7:K+'-06',8:K+'-08',9:K+'-08',10:K+'-08',28:B,29:B}.get(n,'')
        if n in [1,2]:
            assert sha(old('sources/cloud/text/'+pick+'/manuscript.txt'))==c['整理SHA256']
        coverage.append([K,n,c['题名'],q['发文号'],c['起行'],c['止行'],c['整理SHA256'],pick,'此前已选'if pick and pick!=B else '本批上下连选'if pick else '留母稿',c['来源']])
    prev=old('sources/cloud/text/S0289-06/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:51],prev[52:])]==[c['整理SHA256']for c in ch[5:7]]
    assert prev[51]==b'\n'
    prev=old('sources/cloud/text/S0289-08/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:101],prev[102:169],prev[170:])]==[c['整理SHA256']for c in ch[7:10]]
    assert prev[101]==prev[169]==b'\n'
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章'
        toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
        assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='这随便'
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(root/'chapters-443.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a={i:t for i,t in enumerate(s.splitlines(),2363)}
    pieces=[(folder/f'{n:03}.txt').read_bytes()for n in (1,2)]
    assert b''.join(pieces)==raw and sha(raw)==FP and len(raw)==20718 and len(norm(s))==6113
    assert len(toc)==2 and len(a)==111 and len(set(q for q in a.values()if q))==56
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert len(''.join(s.split()))==6871 and not re.search(r'[＊*□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==51 and not re.search('唱|乐队|歌|音乐|曲子',s)
    for j,(r,x)in enumerate(zip(toc,pieces),1):
        q=ch[j+26]
        assert sha(x[:-1]if j==1 else x)==q['整理SHA256']
        if j==1:assert x.endswith(b'\n\n')and q['原分件SHA256']==q['整理SHA256']
        if j==2:
            restore=x.decode().splitlines(True)
            assert restore[74].endswith('”\n')and restore[76].startswith('“')
            restore[74]=restore[74][:-2]+'\n'
            restore[76]='”'+restore[76]
            assert sha(''.join(restore))==q['原分件SHA256']
        assert len(''.join(x.decode().split()))==int(q['整理字符'])
        assert list(r.values())==list(map(str,[B,j,q['题名'],(1,35)[j-1],(34,111)[j-1],q['整理字符'],sha(x),q['来源']]))
    receipts=[['项目表','SHA256','相关条目数']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M and b''.join(mother.splitlines(True)[2362:2473])==raw
        assert len(norm(b''.join(mother.splitlines(True)[:2362]).decode()))==67748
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
            assert not any(k in t for k in ('张随便','精文组','精神文明工作协调小组','这随便','532539049','532540011','532540363','532521281','王季明','自白','丁玄处','苗力摩','随大林','冯译漫','梁逸峰','符有家',FP[:12],*[sha(x)[:12]for x in pieces]))
            receipts.append([file.name,sha(file.read_bytes()),0])
        assert len(receipts)==8
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    for i,key,why in [
        (209,'道歉','词形例，非2409原字'),(823,'年纪','年龄用语'),(1781,'张美','张美照料王季明'),(1935,'否则','后果与转折警示用词'),(1965,'的感觉','对照2417'),(2069,'否则','再次以此词引出不利后果'),
        (2361,'三人','上题结尾，前事保留原位'),(2363,'三人','偶遇，承上题同行'),(2365,'内鬼','寒暄所谈前事'),(2373,'找我','询问来意'),(2375,'一封信','转交书信'),(2379,'王老师','指出写信者'),(2381,'展开','拆信'),(2383,'张首长','信始，交代病中自白动机'),
        (2385,'举人','自述旧时身份与破家'),(2387,'新知识','转入临高求学，明文可照心内容'),(2389,'年近五十','与2395关于年龄的议论照应'),(2391,'天堂神教','小册子介入'),(2393,'五个人','聚成五人核心，呼应2459'),(2395,'侯园园','感情失意，重见2403'),(2397,'那段时间','承上题所说遭际，信未完'),(2399,'符有家','门缝投送者和据点'),(2401,'四位','本人外四人'),(2403,'刺杀','决定行动'),(2405,'推荐了您','目标指向收信人'),(2407,'我只是感叹','病榻反省，原段无句末标点'),(2409,'感叹','下段另起呼告，复现感叹，信止'),
        (2411,'张随便','读者反应，转回外部叙事'),(2413,'信纸','交给同行人'),(2417,'符有家','议论涉案者'),(2421,'口供','依供述复原'),(2427,'马上风','事发缘由'),(2433,'封口','转移现场'),(2439,'文字材料','为何现场失序'),(2443,'目标其实是我','目标与被袭者有别'),(2447,'梁逸峰','首例辨错人'),(2451,'白背心','解释陈洛被误认'),(2455,'最后都没事','两人结局'),(2457,'供述','核对案情'),(2459,'五个','点明人数'),(2461,'更上级','上层组织交蒸包局追查'),(2469,'称呼','追溯疑点'),(2471,'王老师','对话闭引归位'),(2473,'恐怕','人物推断，不据此断言确切死讯'),(2473,'王季明','写信人姓名与收信人感慨'),
        (2475,'总结会','下一题开会'),(2479,'报告','案情报告已毕'),(2481,'符有家','询及处罚'),(2483,'苦役终身','追加处置留下一题'),(2485,'继续追查','上级另查，呼应2461'),(2495,'一但','与2383同形'),(2527,'暂时完结','全系列暂结表述不移入自白')]:
        if i not in a:continue
        z=a[i];j=z.index(key)+1
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        origin=z
        if i==2471:origin=z[:-1]
        if i==2473:origin='”'+z;j+=1
        assert origin.startswith(key,j-1)
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-2362 if 2363<=i<=2473 else '',j,why,sha(origin),q['来源']])
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,x,y,reason in [
        (2383,'一但','一旦','条件引句，2495同形，均不替原字；同音'),
        (2387,'心内容','新内容','同句新知识，字音相同'),
        (2389,'也也','也','同一副词相邻重出，可依原字连作迟疑'),
        (2395,'年级','年纪','2389述年近五十，823为年龄用语，末字按年龄备读'),
        (2399,'不漏痕迹','不露痕迹','潜伏语境，原字未动'),
        (2403,'，，','，','合为一次停顿'),
        (2403,'对大家','大家','前文已有在对象上。对可读作口头重起，去对只备校'),
        (2403,'倒最后','到最后','同音，转入行动准备结束之时'),
        (2407,'我都学生','我的学生','指学生张美，第二个我都引出比较，1781写张美照护。只校第一处'),
        (2407,'我只是感叹','我只是感叹……','原段止于此，下段另起呼语并复见感叹，读作悬停，不补宾语'),
        (2409,'倒一个毫无用处的欠','道一个毫无用处的歉','信首抱歉及全文悔过语境，209道歉为同篇词例，同音'),
        (2409,'后果负责','后果，否则','后接真是让我难以瞑目，1935及2069可核否则引警示语；非原字异本'),
        (2413,'自己咳看看','自己，咳，看看','递信时插入语停顿，保留咳，不另加音效'),
        (2417,'的赶紧','的感觉','评价说话的语气，1965同形结构，仍可能是别的词'),
        (2421,'规轨迹','轨迹','规与轨近音叠出，可依原字作说话复起'),
        (2421,'一下于是','一下，于是','前后为起意与行动，按语义短停'),
        (2453,'那那','那','当句随即改口，自然重说，建议两字均留'),
        (2461,'在塞','再塞','上下句论能否再添其他情节，同音')]:
        n=int(i>=2397);r=i-(2363,2397)[n]
        j=a[i].index(x)+1
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'confession-events':sequence,'confession-lines':lines,'confession-readings':trials,'confession-coverage':coverage}
    if str(v)!='-':out['confession-receipts']=receipts
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-443.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='confession-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
