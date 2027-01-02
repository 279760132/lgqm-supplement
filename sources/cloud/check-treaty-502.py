"""复核 S0049-24。参数为私存根或 -、补遗库根、可选候选目录及 --all。"""
from pathlib import Path
import csv,io,json,hashlib,re,html,unicodedata,argparse,subprocess
from collections import Counter,defaultdict
if not __debug__:raise SystemExit('需启用断言')
BASE='e9e5c71c856582904a92981261a51accd3ddf819'
K='S0049';A=K+'-01';B=K+'-24';E=K+'-39'
FP='30bf631ebdc619249da2f0bbaeaa56f41f4a9f0405cc1529b19a0de25b174395'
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
    edits={int(q['存本行']):q for q in rows('cloud/edits-013')if 24<=int(q['分件'])<=38}
    assert len(edits)==26 and all(z['依据']=='去零宽空格'for z in edits.values())
    prior={K,A,E}
    assert B not in jobs and B not in cat and all(jobs[k]['已生成音频']==jobs[k]['已制成视频']==jobs[k]['已上传B站']=='未见'for k in prior)
    assert jobs[K]['可开始制作']=='待核'and jobs[E]['可开始制作']==jobs[A]['可开始制作']=='是'
    keys=['扬子江战役','镇江－扬州方向','chensf','烫手条款','董事长与钨矿','最后的廷议',FP[:12]]+[q['发文号']for q in parts[23:38]]
    assert {k for k,r in jobs.items()if any(w in str(r)for w in keys)}==prior
    assert {k for k,r in jobs.items()if '扬子江'in r['作品']}==prior|{'S0565','S0577'}
    assert cat[K]['存本SHA256']=='299d6947da27f6c2fdbf7f8f24c33c50ee63ac5f0115674b101fc2f3b4e89209'
    if stage:
        folder=stage/'分章';whole=stage/'02 整理正文.txt';idx=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        idx=[r for r in read(root/'chapters-502.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['分类']=='A'
    assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='chensf'
    raw=whole.read_bytes();text=raw.decode();t=norm(text)
    assert len(idx)==15 and sha(raw)==FP and len(t)==61407 and len(raw)==220011 and count(raw)==72778
    assert len(text.splitlines())==1527 and len(set(x for x in text.splitlines()if x))==764
    assert not re.search(r'[＊□■█�\u200b]|见图|如图|下图|图表|附图|歌词|〔原表',text)
    front=old('sources/cloud/text/'+A+'/manuscript.txt');tail=old('sources/cloud/text/'+E+'/manuscript.txt')
    assert [sha(x)for x in (front,tail)]==[cat[k]['存本SHA256']for k in (A,E)]
    assert [count(x)for x in (front,tail)]==[91896,17977]
    cover=[['母号','原序','目录行','目录题','原楼','发文号','时间','原件题名','013起','013止','去向','选本件号','发布起','发布止','原件SHA256','013分件SHA256','发布分件SHA256','来源']]
    pieces=[];owners=defaultdict(list);dates=[];mapping={};pos=defaultdict(int)
    for i,(c,q,z)in enumerate(zip(ch,toc,parts),1):
        l,h=int(c['起行']),int(c['止行']);uid=z['发文号']
        assert uid==c['发文号或分区']==q['发文号'] and c['顺序']==q['顺序']==z['顺序']==str(i)
        assert c['来源']==z['阅读地址']==q['来源'] and z['署名']=='chensf'and c['来源'].endswith('#pid'+uid)
        assert c['原分件SHA256']==z['分件 SHA-256'] and c['题名']==z['分件名']==q['存件题名']
        assert (c['题名']!=q['目录题名'])==(i in (26,39,40,41))
        dates.append(z['日期']);who=A if i<=23 else B if i<=38 else E
        j=i if who==A else i-23 if who==B else i-38
        x=(folder/f'{j:03}.txt').read_bytes()if who==B else old(f'sources/cloud/text/{who}/chapters/{j:03}.txt')
        extra=(i<23 or 24<=i<38)
        y=x[:-1]if extra else x
        assert y.endswith(b'\n')and (not extra or x.endswith(b'\n\n'))
        assert sha(y)==c['整理SHA256']and count(y)==int(c['整理字符']) and len(y.splitlines())==h-l+1
        pieces.append(y);owners[who].append(x)
        start=pos[who]+1;pos[who]+=len(x.splitlines())
        if who==B:
            assert list(idx[j-1].values())==[B,str(j),c['题名'],str(start),str(pos[who]),c['整理字符'],sha(x),c['来源']]
        cover.append([K,i,q['目录行'],q['目录题名'],z['楼层'],uid,z['日期'],z['分件名'],l,h,who,j,start,pos[who],c['原分件SHA256'],c['整理SHA256'],sha(x),c['来源']])
        for m in range(l,h+1,2):mapping[m]=(i,uid,m-l+1+88*(i==1),c['来源'])
    assert len(set(dates))==41 and len({z['发文号']for z in parts})==41
    assert [b''.join(owners[k])for k in (A,B,E)]==[front,raw,tail]
    body=b'\n'.join(pieces)
    assert count(body)==182651 and sha(body)==cat[K]['存本SHA256']
    a=['']+body.decode().splitlines()
    assert len(a)==3766 and len(mapping)==1883 and all(bool(x)==bool(i%2)for i,x in enumerate(a))
    gaps=[1878,3406,3500,3646]
    assert b''.join(line for i,line in enumerate(body.splitlines(True),1)if i not in gaps)==front+raw+tail
    assert all(body.splitlines(True)[i-1]==b'\n' for i in gaps)
    assert '捷报'in a[1877]and '多费心了'in a[1863]and '多费心了'in a[1881]
    assert '半年之后'in a[3407]and '全文完'in a[3765]
    assert [i for i,x in enumerate(a)if '*'in x]==[2527]and body.count(b'*')==2
    assert [i for i,x in enumerate(a)if 1879<=i<=3405 and '唱'in x]==[3071,3275]
    assert '小调'in a[2957] and '停下'in a[2957]and '知我罪我'in a[3401]and '其惟春秋'in a[3401]
    assert a[3207].startswith('《最后的廷议》 十天光未明')and '明日朝议'in a[3199]
    assert all('夜长梦多'in a[i]for i in (2701,2757)) and all('董事长'in a[i]for i in (2931,2949))
    assert '拟旨'in a[3347]and '联合商社'in a[3347]and '宣读完毕'in a[3351]
    assert [i for i in range(1879,3406)if a[i].count('“')!=a[i].count('”')]==[2697,2701]
    assert text.count('“')==text.count('”')==1014 and text.count('‘')==text.count('’')==123
    assert all(s.count(x)==s.count(y)for s in text.splitlines()for x,y in ('‘’','《》','（）'))
    assert a[2729].count(' ')==92 and '嬉 游 观 望'in a[2729]
    call=[['编号','母行','选本行','发文内行','起位','止位','定位','行SHA256','说明']]
    for word,i,j in [('光明正大',89,84),('陈说明白',94,91),('众人拾柴',131,98)]:
        assert all(a[l][q-1:q+3]==word for l,q in [(2527,i),(2529,j)])
        for l,n in [(2527,i),(2529,j)]:
            call.append([B,l,l-1878,mapping[l][2],n,n+3,word,sha(a[l]),'魏藻德原话'if l==2527 else'叙述者列出所指词语'])
    assert a[2527][128:140]=='还需众人拾柴，** 方能'
    assert '这几个词'in a[2529]and '多数'in a[2529]and '神色各异'in a[2531]
    for n in [136,137]:
        call.append([B,2527,649,189,n,n,'U+002A',sha(a[2527]),'逐枚读星号，标明符号本身，不代入词句'])
    out={'treaty-map':cover,'treaty-signs':call}
    marks={1863:'皇帝嘱托',1877:'前件报捷',1879:'新选本起',1881:'十月十三日，回指嘱托',1883:'金掌柜送件',1885:'条款原题',2029:'写密奏',2033:'十月十四日',2107:'十月十五日',2245:'初议无结论',2251:'朝议当晚',2341:'十月十七日再议',2525:'皇帝裁决',2527:'标点后两星逐符读，未填字',2529:'三项措辞依次复述并解释',2531:'众臣反应',2535:'廷议后仍在争论',2539:'转镇江前线',2547:'人物看地图',2639:'回营',2697:'密信起，跨三段引语',2699:'密信指明孝陵',2701:'密信末催办',2705:'消息传开',2725:'回述太祖、孝陵',2729:'分写空格依原文，依词连读',2757:'重提夜长梦多',2863:'合营商号方案',2869:'会议室地图',2931:'承诺回报董事长事',2941:'拟写公文',2949:'来笺回应',2957:'仅述哼调即止',2969:'魏藻德与三人会谈',3071:'唱为比喻',3199:'预计次日朝议',3205:'当晚',3207:'原题后直接接叙事。十字照留，未补日期',3275:'唱为比喻',3317:'传御医',3347:'拟旨办联合商社',3351:'宣旨',3363:'当夜转入探视',3379:'光时亨伤情',3399:'引典',3401:'孟子与春秋典故，按文义诵读',3405:'夜访后院落复静',3407:'尾声另起，半年后',3765:'全文完'}
    lines=[['编号','原序','发文号','母行','楼内行','本选行','段落定位','行SHA256','来源']]
    for i in sorted(set(range(1879,3406,2))|set(marks)):
        n,uid,u,link=mapping[i]
        lines.append([K,n,uid,i,u,i-1878 if 1879<=i<=3405 else '',marks.get(i,'原题起'if u==1 else'原段'),sha(a[i]),link])
    out['treaty-lines']=lines
    if str(v)=='-':
        assert not all_files
        return out
    f=v/'cloud/013'/K
    assert (f/'02 整理正文.txt').read_bytes()==body
    lib,=v.glob('library/*官坛五辑')
    ind=[r for r in read(lib/'分件行号.csv')if r['编号']==K]
    assert len(ind)==42 and ind[-1]['提取底本 SHA-256']==ind[0]['提取底本 SHA-256']
    u=(f/'附录/001.txt').read_bytes()
    assert (lib/ind[-1]['相对路径']).read_bytes()==u and sha(u)==ann['分件 SHA-256']
    al=['']+u.decode().splitlines()
    assert len(al)==88 and '名字'in al[1]and all(al[int(q['目录行'])]==q['目录题名']for q in toc)
    assert [(i,x)for i,x in enumerate(al)if x and i not in {1,*[int(q['目录行'])for q in toc]}]==[(65,'〔原表 1〕'),(75,'〔原表 2〕')]
    assert [toc[i]['目录行']for i in (30,31,34,35)]==['63','67','73','77']
    photos={i:int(q['来源页图片标签数'])for i,q in enumerate(ind[:41],1)if int(q['来源页图片标签数'])}
    assert photos=={1:1,2:1,4:25,20:7} and ind[-1]['来源页图片标签数']=='1'
    proof=[['编号','原序','母行','发文行','原行零宽位','原行SHA256','选本行SHA256','依据']]
    marked=[];n=0
    for j,(q,c)in enumerate(zip(ind,ch),1):
        orig=(lib/q['相对路径']).read_bytes()
        assert sha(orig)==c['原分件SHA256']==q['分件 SHA-256']and (f/f'分章/{j:03}.txt').read_bytes()==pieces[j-1]
        assert q['来源']==c['来源']and q['发文号或章节号']==c['发文号或分区']
        if not 24<=j<=38:continue
        for u,s in enumerate(orig.decode().splitlines(),1):
            i=int(c['起行'])+u-1
            assert s.replace('\u200b','')==a[i]
            if s!=a[i]:
                seen=[str(m.start()+1)for m in re.finditer('\u200b',s)]
                n+=len(seen);marked.append(i)
                proof.append([B,j,i,u,'、'.join(seen),sha(s),sha(a[i]),edits[i]['依据']])
            if i==2527:
                assert s[135:140]=='，**\u200b 'and seen==['121','139']
    assert marked==sorted(edits) and n==129
    out['treaty-edits']=proof
    receipts=[['项目表','SHA256','题署及发文等命中数']]
    for file in sorted((v/'records/audio').glob('*')):
        if file.suffix not in ('.csv','.json'):continue
        m=file.read_text(encoding='utf-8-sig')
        if file.suffix=='.json':m=json.dumps(json.loads(m),ensure_ascii=False)
        assert not any(k in m for k in keys)
        receipts.append([file.name,sha(file.read_bytes()),0])
    assert len(receipts)==8
    out['treaty-receipts']=receipts
    if str(v)!='-':
        hits=[['编号','对照号','作品','原序','母稿行','本选归一偏移','对方归一偏移','连续长度','同文类型','同文SHA256','对读稿SHA256']]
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
                    l,label=2969,'魏藻德会谈，对方为'+('冷凝云告别'if k=='S0102'else '林长庚问侦察结果')
                    assert i==46649 and n==15 and '魏藻德'in a[l]
                    assert ('冷凝云'if k=='S0102'else'林长庚') in b.decode().splitlines()[5800 if k=='S0102'else 52]
                    assert t[i:i+n] in norm(a[l])
                    hits.append([B,k,name,ordn,l,i,j,n,label,sha(t[i:i+n]),sha(b)])
        done=0
        for q in read(ix):
            if not q['文件']:continue
            k=q['卷号'];l=q['原序']
            if not all_files and (k,l)not in [('2018','9')]:continue
            b=(ix.parent/q['文件']).read_bytes()
            assert sha(b)==q['SHA256']
            inspect(b,k,q['作品']+'·'+q['篇名'],l);done+=1
        assert done==(3523 if all_files else 1)
        assert len(hits)==2
        k='S0102';b=old('sources/cloud/text/S0102/manuscript.txt')
        assert sha(b)==cat[k]['存本SHA256']
        inspect(b,k,cat[k]['作品'],'选本')
        assert len(hits)==3
        out['treaty-parallels']=hits
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-502.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
