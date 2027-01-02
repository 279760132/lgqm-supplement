"""S0289-23。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-23'
BASE='68c08ba93dfdfccb927db5bdc95aa817940deccd'
FP='00f37644013a635f67217ee162c5af7829e7df1eb47f3be1be9a1025e4b22f24'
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
    prior={K,K+'-01',K+'-02',K+'-06',K+'-08',K+'-28',K+'-30'}
    assert {k for k,r in jobs.items()if re.search('丁玄处|李亚阳|陈洛家|丁克森|搜捕在逃者|苗力摩|潘杰鑫|符有家|精文组|张随便|精神文明工作协调小组|冯译漫|梁逸峰',r['作品'])}==prior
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
    for r,m in zip(relevant,['目录47、49、51行','教师家中出事','另起伤人疑点，留原位','现场初查','梁逸峰受伤','失踪线索及医院相遇','本选，陈洛遇刺','本选，三案并议','本选，搜捕收束','卖花承接后转冯译漫，2155行先核','另案交接','书信前半','书信收尾，复核口供','作者另称本案完结','符有家处置与总结会']):
        sequence.append([K,r['发文号'],r['楼层'],r['日期'],r['分区'],r['顺序'],r['分件名'],m,r['分件 SHA-256'],r['阅读地址']])
    assert [(z['存本行'],z['依据'])for z in rows('cloud/edits-013')if z['分件']=='29']==[('2471','下一段段首闭引归位'),('2473','闭引归上段')]
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源']]
    for n,(c,q,r)in enumerate(zip(ch,idx,parts),1):
        assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
        assert c['原分件SHA256']==r['分件 SHA-256']
        pick={1:K+'-01',2:K+'-02',6:K+'-06',7:K+'-06',8:K+'-08',9:K+'-08',10:K+'-08',23:B,24:B,25:B,28:K+'-28',29:K+'-28',30:K+'-30'}.get(n,'')
        if n in [1,2]:
            assert sha(old('sources/cloud/text/'+pick+'/manuscript.txt'))==c['整理SHA256']
        coverage.append([K,n,c['题名'],q['发文号'],c['起行'],c['止行'],c['整理SHA256'],pick,'此前已选'if pick and pick!=B else '本批搜捕行动连选'if pick else '留母稿',c['来源']])
    prev=old('sources/cloud/text/S0289-06/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:51],prev[52:])]==[c['整理SHA256']for c in ch[5:7]]
    assert prev[51]==b'\n'
    prev=old('sources/cloud/text/S0289-08/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:101],prev[102:169],prev[170:])]==[c['整理SHA256']for c in ch[7:10]]
    assert prev[101]==prev[169]==b'\n'
    prev=old('sources/cloud/text/S0289-28/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:33],prev[34:])]==[c['整理SHA256']for c in ch[27:29]]and prev[33]==b'\n'
    assert sha(old('sources/cloud/text/S0289-30/manuscript.txt'))==ch[-1]['整理SHA256']
    assert [(z['分件'],z['存本行'])for z in rows('cloud/edits-013')if z['分件']in ('23','24','25')]==[('24','1939'),('24','1941')]
    assert {k for k,r in jobs.items()if re.search('惊雷|推理|抓捕',r['作品'])}=={'2751','2433','S0165'}
    assert cat['S0165']['分类']=='E' and not cat['S0165']['存本SHA256']
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章'
        toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
        assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='这随便'
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(root/'chapters-451.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a=dict(enumerate(s.splitlines(),1807))
    pieces=[(folder/f'{n:03}.txt').read_bytes()for n in (1,2,3)]
    assert b''.join(pieces)==raw and sha(raw)==FP and len(raw)==27989 and len(norm(s))==7847
    assert len(toc)==3 and len(a)==323 and len(set(q for q in a.values()if q))==162
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert len(''.join(s.split()))==9224 and not re.search(r'[＊*□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==202 and not re.search('唱|乐队|歌|音乐|曲子',s)
    for j,(r,x)in enumerate(zip(toc,pieces),1):
        c=ch[21+j]
        y=x[:-1]if j<3 else x
        assert sha(y)==c['整理SHA256']
        assert list(r.values())==list(map(str,[B,j,c['题名'],(1,129,207)[j-1],(128,206,323)[j-1],c['整理字符'],sha(x),c['来源']]))
        assert len(''.join(x.decode().split()))==int(c['整理字符'])
        z=y.decode().splitlines(True)
        if j==2:
            for u in [4,6]:
                assert z[u].endswith('”\n')
                z[u]=z[u][:-2]+'\n'
        assert sha(''.join(z))==c['原分件SHA256']
    overlap=[['对读号','范围','对读SHA256','本选归一起位','对读归一起位','最长同文','判据']]
    proofs=[['编号','署名','件序','分件行','首位','佐证词','分件SHA256','所在行SHA256','来源','说明']]
    # 两处先选稿与本稿的连续同文，取所有左右均不可再延伸的匹配。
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
                assert k in ['S0289-06','S0289-08']
                assert shared in ('我们的元老院精神文明工作协调小组办公室副主任专员正厅级张随便','的元老院精神文明工作协调小组办公室副主任专员正厅级张随便','元老院精神文明工作协调小组办公室副主任专员正厅级张随便','元老院三亚工委副书记崖州工委书记崖州市长陈洛')
                repeats.append([B,k,i,j,m,shared[-(3 if shared.endswith('张随便')else 2):]+'的职衔和姓名',sha(shared)])
    assert len(repeats)==18
    receipts=[['项目表','SHA256','相关条目数']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M and b''.join(mother.splitlines(True)[1806:2129])==raw
        assert len(norm(b''.join(mother.splitlines(True)[:1806]).decode()))==54591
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
                assert [t.decode().splitlines()[r]for r in (46,48,50,52,54)]==[z['目录题名']for z in idx[22:27]]
            else:assert t.decode().splitlines()==['感谢资瓷，这个案子算是完结了']
        for file in sorted((v/'records/audio').glob('*')):
            if file.suffix not in ('.csv','.json'):continue
            t=file.read_text(encoding='utf-8-sig')
            if file.suffix=='.json':t=json.dumps(json.loads(t),ensure_ascii=False)
            assert not any(k in t for k in ('张随便','精文组','精神文明工作协调小组','这随便','532532460','532533334','532535522','532521281','陈洛家','丁克森','李亚阳','丁玄处','潘杰鑫','苗力摩','符有家','惊雷','推理','抓捕','搜捕在逃者',FP[:12],*[sha(x)[:12]for x in pieces]))
            receipts.append([file.name,sha(file.read_bytes()),0])
        assert len(receipts)==8
        from difflib import SequenceMatcher
        for k,b in [('2751',old('sources/cloud/text/2751/manuscript.txt')),('2433',(v/'cloud/102/2433/02 整理正文.txt').read_bytes())]:
            assert sha(b)==cat[k]['存本SHA256']
            m=SequenceMatcher(None,norm(s),norm(b.decode()),autojunk=False).find_longest_match()
            assert m.size<15
            overlap.append([k,cat[k]['作品'],sha(b),m.a+1,m.b+1,m.size,'题名部分相同，异署且同文短'])
        for k,num,ln in [('S0194',9,113),('S0194',10,43),('S0515',36,1)]:
            word='一定要出重拳'
            if k=='S0194':
                z,=[r for r in parse(old('sources/continued-parts.csv'))if r['编号']==k and r['分区']=='正文'and r['顺序']==str(num)]
                file,=v.glob(f'library/*/分书/{k} */分件/{num:03} *.txt')
                b=file.read_bytes()
                assert sha(b)==z['整理后 SHA256']
                url=z['原帖位置']
            else:
                z,=[r for r in parse(old('sources/cloud/chapters-142.csv'))if r['编号']==k and r['顺序']==str(num)]
                b=(v/'cloud/142/S0515/分章/036.txt').read_bytes()
                assert sha(b)==z['SHA256']
                url=z['来源']
            l=b.decode().splitlines()[ln-1]
            proofs.append([k,cat[k]['署名'],num,ln,l.index(word)+1,word,sha(b),sha(l),url,'异署异作句式，仅作备读参考'])
        assert a[2155].startswith('“')and a[2155].index('”')==33 and '哼着' in a[2155][34:]
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    for i,key,why in [
        (1351,'被打劫','前篇报信，不作最终案情'),(1363,'任天堂','书册称法'),(1527,'***','第19题人物占位未解'),(1535,'***','另一处指称不移补'),(1547,'没有打斗痕迹','前次勘验'),(1579,'扔在','扔在地上用例'),(1693,'梁逸峰','第二名受害者'),(1769,'消失了','失踪线索先见'),(1805,'老张','前题收在呼唤'),
        (1807,'体检','医院见面，续上题呼语'),(1809,'陈洛家','陈洛与秘书姓名各异'),(1823,'安全','询问安保'),(1827,'王老师','伤者保护'),(1831,'伤痕','校园事件插叙'),(1873,'漆','黄老师说明受伤原因'),(1883,'会审','另案交接'),(1885,'警务室','黄老师被带走'),(1887,'插曲','作者转回主事件'),(1897,'陈洛家','遇陈洛秘书'),(1901,'一个人','得知陈洛独行'),(1907,'白背心','陈洛伤后入院，呼应2451'),(1915,'手术室','处理伤口'),(1917,'初中群','李亚阳的喊话'),(1917,'拳头','紧接拍桌动作'),(1919,'一路升级','前两案和本次遇袭的阶段变化'),(1921,'一个在逃','行动目标'),(1933,'要干什么','治疗场景收尾'),
        (1935,'会议室','会议列席人员及缘由'),(1939,'第一起','教师案，卷宗尚未看完'),(1941,'第二起','新进工作人员案'),(1943,'第三起','陈洛遇刺，袭击者数目报告未定'),(1947,'暂时','暂时结案为问题并非宣告'),(1949,'假设','四人是假设'),(1949,'搜捕','失踪者为追查重点'),(1981,'没有打斗痕迹','追查现场异常'),(1987,'最后那个人','再申当务之急'),(1993,'藏身地点','明确排查范围'),(2001,'玄处','新到场人物'),(2011,'偶然','提出质疑，下一题继续'),
        (2013,'沉默','紧接前题'),(2017,'偶然','假设重排'),(2023,'陈洛一枪','陈洛是开枪者，1943称他反击'),(2029,'锁具','转向铁厂线索'),(2033,'对门','排查方向'),(2035,'符有家','标出对门与既有调查'),(2041,'住处','现场排查'),(2053,'退出去','用意见2055'),(2061,'丁克森','秘书配合引出'),(2065,'劫持','现场人质'),(2071,'人质','开始谈判'),(2089,'丁克森','秘书回报'),(2093,'醒了','另一名伤者可供述'),(2099,'向下滑去','现场危机解除'),(2101,'救人','处置现场'),(2105,'枪插回','收枪'),(2109,'能不能救','不推断当场死亡'),(2113,'部分了结','限定结论'),(2115,'人犯的证词','交由警方后续处理'),(2115,'走出了宿舍楼','离场'),(2123,'卖花','引向下一件，完整保留'),(2129,'乱说','原题最末回应'),
        (2137,'一大束花','次题接卖花情节'),(2155,'','第26题原楼第25行（第13个非空段），前34位另核引唱，指纹定位，不录引文'),(2189,'冯译漫','来访'),(2325,'蒸包局','另线移交'),(2331,'潜伏分子','第27题核查对象不同'),(2383,'张首长','第28题转入自白书，已选'),(2443,'认错人','原动机在后题揭示'),(2451,'白背心','解释陈洛遇袭'),(2457,'供述','口供核实'),(2459,'五个','对照1949时点区别'),(2473,'王季明','前案后续收束'),(2483,'苦役终身','另题处置，不重收'),(2521,'职责','参照1827')]:
        if i not in a:continue
        line=a[i]
        if i in (1939,1941):line=line[:-1]
        j=line.index(key)+1
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-1806 if 1807<=i<=2129 else '',j,why,sha(line),q['来源']])
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,x,y,reason in [
        (1809,'以为少年','一位少年','后接一个少女，称量词位，按场景介绍人物'),
        (1827,'指责','职责','所指为保护伤员，2521见职责，读zhí zé'),
        (1905,'直接网','直接往','目的地为手术室，1915再写送医，同音'),
        (1915,'感觉去','赶紧去','医嘱接处理伤口，2039同构。请保留原字'),
        (1917,'初中群','出重拳','犯罪升级和同句拳敲桌面。无调拼音末音节少a可从quan变qun，两部异作三处用例见旁证表，非还原原字'),
        (1919,'虽然是怎么说','虽然是这么说','回指刚才劝说，口语转折'),
        (1925,'撮着牙花子','嘬着牙花子','下文接吸冷气，口语备读，未改原字'),
        (1939,'体检修养','体检休养','回临高体检，同音'),
        (1941,'已经被找到时已','被找到时已','时点已由后一个已表示。保留原句可复起'),
        (1991,'整格网','整个网','指关系网，亦可按网格理解，未定异文'),
        (2017,'这这','这','对话重起，保留两字'),
        (2031,'那有怎','那又怎','话未说完，不续后文'),
        (2031,'话说道一半','话说到一半','同音，接突然停住'),
        (2033,'一个机灵','一个激灵','想到对门线索的瞬间反应'),
        (2057,'言迄','言讫','语毕转身，同音'),
        (2061,'文件仍在','文件扔在','1579有扔在地上，亦可解作文件仍留在原处，不强定'),
        (2061,'们那边','门那边','2049对着大门，瞬间从门内有声到开门，备读mén'),
        (2061,'怕挞','啪嗒','开门拟声词，不制作或加入声效'),
        (2077,'蚌埠住了','绷不住了','网络谐写，按原形保留，不改写人物口气'),
        (2077,'嘞的更紧','勒得更紧','2065有卡脖子的动作，程度补语'),
        (2087,'劝降、虽然','劝降。虽然','前后分句，顿号处作停顿'),
        (2099,'“碰”','“砰”','文内拟声，后接救人、收枪，不另配声效'),
        (2123,'买书花','买束花','卖花语境与下一题2137一大束花照应，同音')]:
        n=int(i>=1935)+int(i>=2013);r=i-(1807,1935,2013)[n]
        j=a[i].index(x)+1
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'manhunt-repeats':repeats,'manhunt-events':sequence,'manhunt-lines':lines,'manhunt-readings':trials,'manhunt-coverage':coverage}
    if str(v)!='-':out.update({'manhunt-receipts':receipts,'manhunt-matches':overlap,'manhunt-witness':proofs})
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-451.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='manhunt-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
