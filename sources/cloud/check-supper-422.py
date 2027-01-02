"""S0289-06。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-06'
BASE='41495a88d59c30976e28d1874ae8e8c4360404e9'
FP='7dc05a3d7c1fb66751d2056b9d91741d551835e09d2e563ef31783d17e10c7d1'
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
    prior={K,K+'-01',K+'-02'}
    assert {k for k,r in jobs.items()if re.search('晚宴|精文组|张随便|精神文明工作协调小组|冯译漫|梁逸峰',r['作品'])}==prior
    assert B not in jobs and B not in cat and all(z['版本指纹']!=FP[:12]for z in jobs.values())
    assert cat[K]['存本SHA256']==M and jobs[K]['可开始制作']=='待核'
    assert all(jobs[k][w]=='未见' for k in prior for w in ('已生成音频','已制成视频','已上传B站'))
    ch=rows('cloud/chapters-013');idx=rows('cloud/toc-013');nine=rows('collection-9-parts')
    parts=[z for z in nine if z['分区']=='正文'];ann=[z for z in nine if z['分区']=='附录']
    assert len(parts)==len(ch)==len(idx)==30 and len(ann)==2
    assert [z['发文号']for z in ann]==['532521281','532540363']and all(z['署名']=='这随便'for z in nine)
    assert [z['题名']for z in ch[4:8]]==['办公厅谈话','晚宴（上）','晚宴（下）','婚前准备']
    assert [z['发文号']for z in idx[5:7]]==['532525319','532525540']
    assert [z['目录题名']for z in idx[5:7]]==['15楼：晚宴（上）','16楼：晚宴（下）']
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源']]
    for n,(c,q,r)in enumerate(zip(ch,idx,parts),1):
        assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
        assert c['原分件SHA256']==r['分件 SHA-256']
        pick={1:K+'-01',2:K+'-02',6:B,7:B}.get(n,'')
        if n in [1,2]:
            assert sha(old('sources/cloud/text/'+pick+'/manuscript.txt'))==c['整理SHA256']
        coverage.append([K,n,c['题名'],q['发文号'],c['起行'],c['止行'],c['整理SHA256'],pick,'此前已选'if n<3 else '本批上下合选'if pick else '留母稿',c['来源']])
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章'
        toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
        assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='这随便'
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(root/'chapters-422.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a={i:t for i,t in enumerate(s.splitlines(),283)}
    pieces=[(folder/f'{n:03}.txt').read_bytes()for n in (1,2)]
    assert b''.join(pieces)==raw and sha(raw)==FP and len(raw)==15526 and len(norm(s))==4383
    assert len(toc)==2 and len(a)==161 and len(set(q for q in a.values()if q))==81
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert len(''.join(s.split()))==5143 and not re.search(r'[＊*□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==90 and all(t in a[327] for t in ['表演','全场','大合唱','气氛'])
    assert [i for i,q in a.items()if '唱'in q]==[327]and not re.search('[“”‘’：]',a[327])
    for j,(r,x)in enumerate(zip(toc,pieces),1):
        q=ch[j+4]
        assert sha(x[:-1]if j==1 else x)==q['原分件SHA256']==q['整理SHA256']
        assert len(''.join(x.decode().split()))==int(q['整理字符'])
        assert list(r.values())==list(map(str,[B,j,q['题名'],1 if j==1 else 53,52 if j==1 else 161,q['整理字符'],sha(x),q['来源']]))
    receipts=[['项目表','SHA256','相关条目数']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M and b''.join(mother.splitlines(True)[282:443])==raw
        assert len(norm(b''.join(mother.splitlines(True)[:282]).decode()))==10805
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
                assert [t.decode().splitlines()[r]for r in (12,14)]==[z['目录题名']for z in idx[5:7]]
        for file in sorted((v/'records/audio').glob('*')):
            if file.suffix not in ('.csv','.json'):continue
            t=file.read_text(encoding='utf-8-sig')
            if file.suffix=='.json':t=json.dumps(json.loads(t),ensure_ascii=False)
            assert not any(k in t for k in ('张随便','精文组','精神文明工作协调小组','这随便','532525319','532525540','532521281','晚宴（上）','晚宴（下）','冯译漫','梁逸峰',FP[:12]))
            receipts.append([file.name,sha(file.read_bytes()),0])
        assert len(receipts)==8
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    for i,j,key,why in [
        (279,48,'入场券','上题递票，未选'),(283,47,'出示了入场券','入场，篇内自述人物和活动'),
        (285,25,'旋律','会场背景，只读文字'),(285,111,'被以','保留两个被，依逗号停顿'),
        (287,233,'规划民','母篇反复用此写法，照存'),(291,6,'雷猴','邻座开口问好，保留口音'),
        (293,12,'张随便','本人报姓名'),(297,69,'江兄','梁逸峰口中称呼'),(297,172,'进行曲','节目名所在叙述，不演唱'),
        (301,27,'主持人上台','主持人上台后可短停，姓名与下文相合'),(311,2,'江兄','梁逸峰再称'),
        (319,31,'上头','停顿后接新的发言'),(327,80,'合唱','概述台上表演和宾客反应，只读叙述'),
        (329,34,'张琪','主持人揭晓名单'),(331,7,'10桌5号','末号入围'),(333,16,'恭喜','同桌祝贺'),
        (333,33,'到期喜来','下接催促，拟读道起喜来'),(335,30,'走到后台','接上题入围后出发'),
        (335,203,'冯译漫','重逢'),(337,71,'舞伴','邀请'),(341,31,'旋律','入场背景，纯叙述'),
        (365,39,'乐','舞曲停止，不插入声音'),(365,80,'舞池中央','两人迟退场'),
        (369,107,'陈洛','老友出现'),(375,5,'江兄','称谓与上篇一致'),(383,55,'元老','席间说出身份'),
        (385,18,'恭喜','全桌起哄'),(397,11,'并肩走着','散场同行'),(425,24,'任天堂','另案线索仅是散场话题'),
        (433,41,'周洞天差','比较语境'),(443,16,'体育场门前','末段以场馆照应开头'),
        (445,6,'刚醒来','次题翌日，未选'),(519,30,'张琪','后篇同名人物'),(525,18,'主持人','回指晚宴主持人'),
        (1029,110,'不比','同篇比较句'),(1517,71,'费了九牛二虎之力','同篇费力措辞')]:
        if i not in a:continue
        z=a[i];assert z.startswith(key,j-1),(i,j,key)
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-282 if 283<=i<=443 else '',j,why,sha(z),q['来源']])
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,j,x,y,reason in [
        (333,33,'到期','道起','第16位恭喜，下接喜来，qī试读qǐ，保留原字'),
        (383,38,'废','费','下接好大劲，参母1517费力用法，同音'),
        (421,18,'道','到','问得信息，接结果补语，同音'),
        (433,40,'必','比','与周洞天比较，参1029比较句，bì试读bǐ')]:
        n=int(i>334);r=i-(335 if n else 283)
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]and len(x)==len(y)
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'supper-lines':lines,'supper-readings':trials,'supper-coverage':coverage}
    if str(v)!='-':out['supper-receipts']=receipts
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-422.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='supper-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
