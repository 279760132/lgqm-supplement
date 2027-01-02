"""复核 S0049-01。参数为私存根或 -、补遗库根、可选候选目录及 --all。"""
from pathlib import Path
import csv,io,json,hashlib,re,html,unicodedata,argparse,subprocess
from collections import Counter,defaultdict
if not __debug__:raise SystemExit('需启用断言')
BASE='ec486f3fde344f223b1b1fb5d8274d9bb5a59fce'
K='S0049';B=K+'-01';E=K+'-39'
FP='d01ab5185433023a1c33d9fe9bf4fb3b6f9527d4a4f57629cefb0800d9f063ac'
def sha(x):return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()
def count(b):return len(''.join(b.decode().split()))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def data(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(f):return data(f.read_bytes())
def build(v,p,stage=None,all_files=False):
    def old(f):return subprocess.check_output(['git','-C',str(p),'show',BASE+':'+f])
    def rows(f):return [q for q in data(old('sources/'+f+'.csv')) if q['编号']==K]
    jobs={q['编号']:q for q in data(old('production/list.csv'))}
    cat={q['编号']:q for q in data(old('sources/cloud/catalog.csv'))}
    ch=rows('cloud/chapters-013');toc=rows('cloud/toc-013');five=rows('collection-5-parts')
    parts=[q for q in five if q['分区']=='正文'];ann,=[q for q in five if q['分区']=='附录']
    assert ann['发文号']==parts[0]['发文号']=='532646206'
    assert len(ch)==len(toc)==len(parts)==41 and len(five)==42
    edits={int(q['存本行']):q for q in rows('cloud/edits-013')if int(q['分件'])<=23}
    assert len(edits)==15 and {i for i,r in edits.items()if '零宽'not in r['依据']}=={327,329,971}
    assert B not in jobs and B not in cat and all(jobs[k]['已生成音频']==jobs[k]['已制成视频']==jobs[k]['已上传B站']=='未见'for k in (K,E))
    assert jobs[K]['可开始制作']=='待核'and jobs[E]['可开始制作']=='是'
    assert cat[K]['存本SHA256']=='299d6947da27f6c2fdbf7f8f24c33c50ee63ac5f0115674b101fc2f3b4e89209'
    assert (cat['S0565']['署名'],cat['S0577']['署名'])==('snow','MoneylessHui')
    assert {k for k,r in jobs.items() if '扬子江'in r['作品']}=={K,E,'S0565','S0577'}
    keys=['扬子江战役','镇江－扬州方向','chensf','喜峰口','铁锁横江','血肉砧板','雪白血红','皇太极的决断',FP[:12]]+[q['发文号'] for q in parts[:23]]
    assert {k for k,r in jobs.items() if any(s in str(r)for s in keys)}=={K,E}
    tail=old('sources/cloud/text/'+E+'/manuscript.txt')
    assert sha(tail)==cat[E]['存本SHA256']
    pos=0
    for c in ch[38:]:
        n=int(c['止行'])-int(c['起行'])+1
        assert sha(b''.join(tail.splitlines(True)[pos:pos+n]))==c['整理SHA256'];pos+=n
    assert pos==len(tail.splitlines())==357
    if stage:
        folder=stage/'分章';whole=stage/'02 整理正文.txt';idx=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
        assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='chensf'
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        idx=[r for r in read(root/'chapters-490.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='chensf' and entry['分类']=='A'
    raw=whole.read_bytes();text=raw.decode();t=norm(text);a=['']+text.splitlines()
    assert len(idx)==23 and len(a)==1878 and sha(raw)==FP and count(raw)==91896 and len(raw)==277118 and len(t)==78423
    assert all(bool(x)==bool(i%2)for i,x in enumerate(a))
    assert not re.search(r'[*＊□■█�\u200b]|见图|如图|下图|图表|附图|歌词',text)
    assert [i for i,s in enumerate(a)if '唱'in s]==[567,1521]
    assert text.count('插图')==1 and '铜版画插图'in a[791]
    assert [i for i,s in enumerate(a)if '地图'in s]==[769,775]
    assert [(i,s.count('X'))for i,s in enumerate(a)if 'X'in s]==[(231,2),(237,1),(243,3),(247,4),(253,1)]
    assert [(i,s.count('“')-s.count('”'))for i,s in enumerate(a)if s.count('“')!=s.count('”')]==[(321,1),(323,-1)]
    assert all(s.count(x)==s.count(y)for s in a for x,y in ('‘’','《》','（）'))
    assert text.count('“')==text.count('”')==978 and text.count('‘')==119
    assert {q for q,n in Counter(a).items()if q and n>1}=={'任务：','结论：','兄弟们！'}
    assert a[45]==a[55] and a[111]==a[175] and a[183]==a[213]
    cover=[['母号','原序','首楼目录行','首楼目录题','楼层','发文号','日期','发文题名','013起行','013止行','分选去向','发布起行','发布止行','五辑原件SHA256','013分件SHA256','本批分件SHA256','来源']]
    proof=[['编号','原序','发文号','013行','原楼行','原分件行','原行SHA256','选本行SHA256','说明']]
    pieces=[];prior=[];edited=[];dates=[]
    for i,(c,q,r) in enumerate(zip(ch,toc,parts),1):
        l,h=map(int,(c['起行'],c['止行']));uid=r['发文号']
        assert c['发文号或分区']==uid==q['发文号']and c['顺序']==q['顺序']==r['顺序']==str(i)
        assert c['来源']==r['阅读地址']==q['来源'] and r['署名']=='chensf'
        assert c['原分件SHA256']==r['分件 SHA-256'] and c['题名']==r['分件名']==q['存件题名']
        dates.append(tuple(map(int,re.findall(r'\d+',r['日期']))))
        pick=B if i<=23 else E if i>=39 else '留母稿'
        start=end=dg=''
        if i<=23:
            assert c['题名']==q['目录题名'] and a[l].startswith(c['题名'])
            start=l;end=h+int(i<23)
            x=(folder/f'{i:03}.txt').read_bytes()
            assert x==b''.join(raw.splitlines(True)[l-1:end])
            y=x[:-1] if i<23 else x
            assert sha(y)==c['整理SHA256']
            dg=sha(x)
            assert list(idx[i-1].values())==[B,str(i),c['题名'],str(start),str(end),c['整理字符'],dg,c['来源']]
            assert count(y)==int(c['整理字符'])
            pieces.append(x)
        cover.append([K,i,q['目录行'],q['目录题名'],r['楼层'],uid,r['日期'],r['分件名'],l,h,pick,start,end,c['原分件SHA256'],c['整理SHA256'],dg,c['来源']])
    assert dates==sorted(dates) and len(set(dates))==41 and len({r['发文号']for r in parts})==41
    assert b''.join(pieces)==raw
    assert parts[22]['发文号']=='532646798' and parts[23]['发文号']=='532647026'
    assert '十一日'in a[1731]and '多费心了'in a[1863]
    assert all(x in a[1707]for x in ['四百七十三','亡三百六十四','存一百零九','八十七','三十一'])
    assert all(x in a[1817]for x in ['两千零七十六','一千六百七十二','四百零四','一百一十'])
    assert '三分之二'in a[1687] and '三分之二'in a[1725]
    assert all('五万石'in a[i]for i in (1275,1277,1869))
    io_marks={5:'行动代号',11:'军事与政治目标分列，2.1至2.3原段相连',45:'南线任务',55:'北线任务',65:'原计划待定，不补地名',77:'行动相对日期',111:'总方案结论',115:'内嵌附录原位置',117:'惊蛰预案题名',141:'按原字母读行动日期',151:'方案用泛称',175:'预案结论',183:'阵前呼语',213:'再呼，非重段',221:'发起行动',231:'模拟电报日期，X照读字母',237:'编号的X亦照读',243:'第一阶段完成，日期占位原样',247:'两地时间各两枚X',249:'漕运截断',253:'拂晓行动日期占位',261:'惊蛰行动回报',299:'电文完',303:'转明廷纪年',321:'李明睿引语开始',323:'同一发言段末闭引',351:'强调叠词原留',541:'引六国论',559:'与S0905均有对偶句',567:'只叙背景声音',769:'室内陈设',775:'人物指地图',807:'与S0079同动作短语',965:'条陈转入朝堂',1191:'引孙子',1267:'烛光原有二见',1275:'放行首批漕船与军粮',1277:'再述五万石',1375:'点兵',1427:'粮食运输有时差',1443:'吃饱后军心稍稳',1521:'只叙背景声音',1661:'守军反应',1673:'王二狗仍活着',1679:'老赵身亡',1685:'哨官报告在册与能听令者',1687:'人物概称三分之二',1689:'敌军撤走',1707:'刘破虏口授数字',1709:'文书复问',1711:'要求写五百',1719:'请援',1725:'再称三分之二',1731:'十月十一日朝会',1741:'条款仍未知',1767:'猛如虎奏，追述十月九日',1775:'奏报称毙伤逾三千',1783:'听者改称毙敌',1817:'另读伤亡附页',1823:'转述刘破虏请援',1829:'改称斩首三千',1863:'皇帝托付继续交涉',1869:'陈新甲回述漕粮北运使得守住',1873:'后续经费未决',1877:'捷报传开',1879:'下一题题名',1881:'十月十三日回府，回指费心',1883:'金掌柜另交条款',1885:'看条文',2527:'母稿留双星',2529:'复提众人拾柴，未引出双星原词'}
    out={'river-coverage':cover}
    if str(v)!='-':
        f=v/'cloud/013'/K
        m=(f/'02 整理正文.txt').read_bytes()
        assert sha(m)==cat[K]['存本SHA256'] and b''.join(m.splitlines(True)[:1877])==raw
        a=['']+m.decode().splitlines()
        assert a[1878]==''and '十月十三'in a[1881] and '多费心了'in a[1881]
        assert [i for i,s in enumerate(a)if '*'in s]==[2527] and a[2527][135:137]=='**'
        home,=v.glob('library/*官坛五辑/分书/S0049 *')
        orig,=(home/'附录').glob('001 *.txt')
        u=(f/'附录/001.txt').read_bytes()
        assert orig.read_bytes()==u and sha(u)==ann['分件 SHA-256']
        al=u.decode().splitlines()
        assert len(al)==87 and all(al[int(q['目录行'])-1]==q['目录题名'] for q in toc)
        assert [al[i-1]for i in (65,75)]==['〔原表 1〕','〔原表 2〕']
        for j,c in enumerate(ch,1):
            path,=(home/'分件').glob(f'{j:03} *.txt');o=path.read_bytes()
            x=(f/f'分章/{j:03}.txt').read_bytes()
            assert sha(o)==c['原分件SHA256']and sha(x)==c['整理SHA256']
            prior.append(x)
            if j<=23:
                origlines=o.decode().splitlines()
                for u,y in enumerate(origlines,1):
                    i=int(c['起行'])+u-1
                    if a[i]==y:continue
                    assert i in edits
                    z=y.replace('\u200b','')
                    if i==327:z+='”'
                    if i==329:assert z.startswith('” ');z=z[2:]
                    if i==971:z=z.replace('信息。张缙彦','信息。“张缙彦')
                    assert z==a[i],i
                    edited.append(i)
                    proof.append([B,j,c['发文号或分区'],i,u+88*int(j==1),u,sha(y),sha(z),edits[i]['依据']])
            if j==29:assert o.decode().splitlines()[188][135:140]=='，**\u200b '
        assert edited==sorted(edits)
        assert b'\n'.join(prior)==m and b''.join(prior[38:])==tail
        out['river-edits']=proof
        survey=[['题号','分件','分件行','起位','零宽前类','零宽后类','分件SHA256']]
        files=sorted(v.glob('library/*官坛*辑/分书/*/分件/*.txt'))
        assert len(files)==1505 and len({q.parents[3]for q in files})==11
        def kind(c):return '星号'if c=='*' else '普通空格'if c==' ' else '文字'if c.isalnum()else '句读等'if c else '行界'
        for file in files:
            b=file.read_bytes()
            if b'\xe2\x80\x8b'not in b:continue
            for n,l in enumerate(b.decode('utf-8-sig').splitlines(),1):
                for hit in re.finditer('\u200b',l):
                    i=hit.start()
                    survey.append([file.parent.parent.name.split()[0],int(file.name[:3]),n,i+1,kind(l[i-1:i]),kind(l[i+1:i+2]),sha(b)])
        assert Counter(r[0]for r in survey[1:])=={'S0049':142,'S0003':1,'S0087':6}
        assert [r[:4]for r in survey[1:] if '星号'in r[4:6]]==[[K,29,189,139]]
        out['river-spaces']=survey
        receipts=[['项目表','SHA256','独有题署及发文号等命中数']]
        for file in sorted((v/'records/audio').glob('*')):
            if file.suffix not in ('.csv','.json'):continue
            m=file.read_text(encoding='utf-8-sig')
            if file.suffix=='.json':m=json.dumps(json.loads(m),ensure_ascii=False)
            assert not any(k in m for k in keys)
            receipts.append([file.name,sha(file.read_bytes()),0])
        assert len(receipts)==8
        out['river-receipts']=receipts
    elif all_files:raise ValueError('--all 需私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','说明','行SHA256','来源']]
    for i in sorted(set(range(1,1878,2))|set(io_marks)):
        if i>=len(a):continue
        q,=[c for c in ch if int(c['起行'])<=i<=int(c['止行'])]
        u=i-int(q['起行'])+1+88*int(q['顺序']=='1')
        msg=io_marks.get(i,edits[i]['依据']if i in edits else '原题起'if int(q['起行'])==i else '原段')
        lines.append([K,q['顺序'],q['发文号或分区'],i,u,i if i<=1877 else '',msg,sha(a[i]),q['来源']])
    out['river-lines']=lines
    trial=raw.replace('烛光烛光'.encode(),'烛光'.encode())
    assert raw.count('烛光烛光'.encode())==1 and count(trial)==91894 and '烛光烛光'in a[1267]
    back=trial.splitlines(True)
    back[1266]=back[1266].replace('烛光'.encode(),'烛光烛光'.encode(),1)
    assert b''.join(back)==raw
    out['river-reading']=[['编号','分件','原楼行','母行','起位','原字','仅试排','原句行SHA256','试排全篇SHA256','回退全篇SHA256'],[B,17,37,1267,a[1267].index('烛光烛光')+1,'烛光烛光','烛光',sha(a[1267]),sha(trial),sha(raw)]]
    if str(v)!='-':
        hits=[['编号','对照号','作品','原序','本选行','本选归一偏移','对方归一偏移','连续长度','同文类型','同文SHA256','对读稿SHA256']]
        ix,=v.glob('library/*总集/底稿索引.csv')
        grams=defaultdict(list)
        for i in range(len(t)-14):grams[t[i:i+15]].append(i)
        def inspect(b,k,name,ordn):
            y=norm(b.decode('utf-8-sig'))
            for j in range(len(y)-14):
                for i in grams.get(y[j:j+15],[]):
                    if i*j and t[i-1]==y[j-1]:continue
                    n=15
                    while i+n<len(t)and j+n<len(y)and t[i+n]==y[j+n]:n+=1
                    l,label={16834:(541,'以地事秦引文'),50481:(1191,'孙子引文'),31873:(807,'人物动作与语气'),18498:(559,'对偶引语')}[i]
                    assert t[i:i+n] in norm(a[l])
                    hits.append([B,k,name,ordn,l,i,j,n,label,sha(t[i:i+n]),sha(b)])
        done=0
        for q in read(ix):
            if not q['文件']:continue
            k=q['卷号'];l=q['原序']
            if not all_files and (k,l)not in [('1004','0027'),('2460','1')]:continue
            b=(ix.parent/q['文件']).read_bytes()
            assert sha(b)==q['SHA256']
            inspect(b,k,q['作品'],l);done+=1
        assert done==(3523 if all_files else 2)
        assert len(hits)==3
        for k,d,f in [('S0079','038','00 存本.txt'),('S0905','153','00 存本.txt'),('2460','023','02 整理正文.txt')]:
            b=(v/'cloud'/d/k/f).read_bytes()
            assert sha(b)==cat[k]['存本SHA256']
            inspect(b,k,cat[k]['作品'],'选本')
        assert len(hits)==6 and max(r[7] for r in hits[1:])==19
        out['river-parallels']=hits
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-490.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='river-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
