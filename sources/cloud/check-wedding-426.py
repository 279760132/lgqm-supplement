"""S0289-08。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-08'
BASE='a9456e5756092e9646cf0b0e92e3780282424814'
FP='36e800b8ffd88688e8f25533851c0309b58ea1041b9424228337c67954d019b8'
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
    prior={K,K+'-01',K+'-02',K+'-06'}
    assert {k for k,r in jobs.items()if re.search('婚前准备|随大林|卢椰娃|随维利|精文组|张随便|精神文明工作协调小组|冯译漫|梁逸峰',r['作品'])}==prior
    assert B not in jobs and B not in cat and all(z['版本指纹']!=FP[:12]for z in jobs.values())
    assert cat[K]['存本SHA256']==M and jobs[K]['可开始制作']=='待核'
    assert all(jobs[k][w]=='未见' for k in prior for w in ('已生成音频','已制成视频','已上传B站'))
    ch=rows('cloud/chapters-013');idx=rows('cloud/toc-013');nine=rows('collection-9-parts')
    parts=[z for z in nine if z['分区']=='正文'];ann=[z for z in nine if z['分区']=='附录']
    assert len(parts)==len(ch)==len(idx)==30 and len(ann)==2
    assert [z['发文号']for z in ann]==['532521281','532540363']and all(z['署名']=='这随便'for z in nine)
    assert [z['题名']for z in ch[4:8]]==['办公厅谈话','晚宴（上）','晚宴（下）','婚前准备']
    assert [z['发文号']for z in idx[7:11]]==['532526048','532526049','532526355','532526512']
    assert [z['目录题名']for z in idx[7:10]]==['17楼：婚前准备','18楼：回家','19楼：婚宴']
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源']]
    for n,(c,q,r)in enumerate(zip(ch,idx,parts),1):
        assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
        assert c['原分件SHA256']==r['分件 SHA-256']
        pick={1:K+'-01',2:K+'-02',6:K+'-06',7:K+'-06',8:B,9:B,10:B}.get(n,'')
        if n in [1,2]:
            assert sha(old('sources/cloud/text/'+pick+'/manuscript.txt'))==c['整理SHA256']
        coverage.append([K,n,c['题名'],q['发文号'],c['起行'],c['止行'],c['整理SHA256'],pick,'此前已选'if pick and pick!=B else '本批三题连选'if pick else '留母稿',c['来源']])
    prev=old('sources/cloud/text/S0289-06/manuscript.txt').splitlines(True)
    assert [sha(b''.join(x))for x in (prev[:51],prev[52:])]==[c['整理SHA256']for c in ch[5:7]]
    assert prev[51]==b'\n'
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章'
        toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
        assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='这随便'
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(root/'chapters-426.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a={i:t for i,t in enumerate(s.splitlines(),445)}
    pieces=[(folder/f'{n:03}.txt').read_bytes()for n in (1,2,3)]
    assert b''.join(pieces)==raw and sha(raw)==FP and len(raw)==24970 and len(norm(s))==7124
    assert len(toc)==3 and len(a)==213 and len(set(q for q in a.values()if q))==107
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert len(''.join(s.split()))==8259 and not re.search(r'[＊*□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==131 and all(t in a[615] for t in ('巡游','拜堂','改口','吃席'))
    assert '唱' not in s and '乐队' in a[629].rsplit('”',1)[1]
    for j,(r,x)in enumerate(zip(toc,pieces),1):
        q=ch[j+6]
        assert sha(x[:-1]if j<3 else x)==q['原分件SHA256']==q['整理SHA256']
        assert len(''.join(x.decode().split()))==int(q['整理字符'])
        assert list(r.values())==list(map(str,[B,j,q['题名'],(1,103,171)[j-1],(102,170,213)[j-1],q['整理字符'],sha(x),q['来源']]))
    receipts=[['项目表','SHA256','相关条目数']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M and b''.join(mother.splitlines(True)[444:657])==raw
        assert len(norm(b''.join(mother.splitlines(True)[:444]).decode()))==15188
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
                assert [t.decode().splitlines()[r]for r in (16,18,20)]==[z['目录题名']for z in idx[7:10]]
        for file in sorted((v/'records/audio').glob('*')):
            if file.suffix not in ('.csv','.json'):continue
            t=file.read_text(encoding='utf-8-sig')
            if file.suffix=='.json':t=json.dumps(json.loads(t),ensure_ascii=False)
            assert not any(k in t for k in ('张随便','精文组','精神文明工作协调小组','这随便','532526048','532526049','532526355','532521281','婚前准备','卢椰娃','随维利','随大林','冯译漫','梁逸峰',FP[:12]))
            if file.name in ('底稿对照.csv','逐集视频.csv'):
                hits=[(r['卷号'],r.get('原序')or r['分P'])for r in read(file) if '回家'in r['标题']or '婚宴'in r['标题']]
                assert hits==[('2006','58'),('2011','27'),('2011','28'),('2026','65')]
            receipts.append([file.name,sha(file.read_bytes()),0])
        assert len(receipts)==8
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    for i,j,key,why in [
        (443, 16, '体育场门前', '上一选本结尾，不重复'),
        (445, 6, '刚醒来', '翌日交代视角及昨晚余波'),
        (447, 16, '随大林', '婚礼当事人出场'),
        (465, 4, '请假结婚', '申请结婚'),
        (469, 20, '准了', '允婚假'),
        (469, 99, '娘家', '元老院作后援'),
        (473, 112, '胡清白', '保留本楼用字'),
        (475, 100, '对不起你', '采购犯难，末段呼应'),
        (477, 31, '。；', '同一停顿'),
        (479, 128, '喜糖', '采购婚礼用品'),
        (491, 8, '寄回去', '安排运输'),
        (497, 1, '东市', '采购用古诗典故，只读叙述'),
        (507, 19, '正式事件', '叙述相逢'),
        (537, 89, '转交', '请转交礼物，另线保留'),
        (545, 16, '转告', '晚宴余波'),
        (547, 4, '首长', '随行人员集合'),
        (553, 7, '同志们', '对照591'),
        (555, 37, '小任务', '伏笔指婚后另一行程'),
        (559, 42, '指导员', '预置身份，至653揭晓'),
        (563, 5, '黎寨', '到达故乡'),
        (575, 49, '家具', '新居布置'),
        (591, 8, '同志门', '村长致意'),
        (601, 21, '亲家', '会亲'),
        (603, 22, '卢椰娃', '新娘来历'),
        (605, 103, '此起彼伏', '对照633'),
        (607, 35, '怀里', '两人重逢'),
        (615, 92, '绕村巡游', '列举婚礼四项流程'),
        (617, 1, '新娘', '对读新浪'),
        (617, 66, '绕村寨一周', '巡游完成'),
        (619, 48, '拜堂', '开始行礼'),
        (623, 58, '暂代', '请代理家长'),
        (625, 47, '元老院', '请拜元老院，照应469'),
        (629, 131, '礼仪既成', '拜堂完成'),
        (629, 158, '乐队', '只叙述演奏，未载歌词或曲谱'),
        (631, 16, '驱邪式', '当地加设仪式保留'),
        (633, 76, '改口费', '改口完成'),
        (633, 440, '舅舅', '赶到接花'),
        (635, 187, '男方家长', '舅舅入席'),
        (637, 7, '分餐制', '已吃席'),
        (637, 22, '新郎', '对照617'),
        (645, 16, '狼吞虎咽', '新郎入席用饭'),
        (647, 2, '维利', '舅舅之名'),
        (649, 11, '随维利', '对照655姓氏'),
        (653, 66, '张首长', '当众揭明身份'),
        (655, 177, '恢复宴乐', '座位及宴席秩序恢复'),
        (657, 9, '对不起你', '与475呼应'),
        (659, 5, '这个婚礼', '次题回顾婚礼，未选'),
        (665, 13, '行商', '新行程，未选'),
        (669, 37, '婚假', '交代假期，未选'),
        (675, 29, '风景', '途中观察，未选'),
        (693, 50, '眼光', '追问辨人，未选'),
        (699, 24, '合影', '后文解释辨人，不倒剪进婚宴')]:
        if i not in a:continue
        z=a[i];assert z.startswith(key,j-1),(i,j,key)
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-444 if 445<=i<=657 else '',j,why,sha(z),q['来源']])
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,j,x,y,reason in [
        (507, 19, '正式', '正是', '接女主姓名，叙述对面来客，同音备读'),
        (575, 39, '充满了来了', '充满了', '两种句式叠合，可连原字作口语顿挫。删重仅备试，未排除来了为原意'),
        (591, 8, '同志门', '同志们', '553与559明见同一称呼，门可轻读作们'),
        (617, 17, '新浪', '新郎', '与同句新娘并举，637新郎新娘明写，làng拟读láng'),
        (617, 231, '相亲们', '乡亲们', '向沿途村民招手，同音'),
        (629, 154, '一只', '一支', '量词接乐队，同音'),
        (633, 216, '此起披伏', '此起彼伏', '605同场景写此起彼伏，pī拟读bǐ'),
        (635, 140, '是是', '是', '相邻重字，备试删重，原字亦可按停顿复说'),
        (643, 8, '考的是', '靠的是', '上下句对举，尽欢取决于气氛，kǎo拟读kào'),
        (655, 32, '连性', '连姓', '随大林与舅舅随维利同姓，同音'),
        (655, 122, '有接过', '又接过', '此前舅舅拜见，张随便劝众人起身后舅舅再次发言。也可保留有，非唯一')]:
        n=int(i>546)+int(i>614);r=i-(445,547,615)[n]
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'wedding-lines':lines,'wedding-readings':trials,'wedding-coverage':coverage}
    if str(v)!='-':out['wedding-receipts']=receipts
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-426.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='wedding-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
