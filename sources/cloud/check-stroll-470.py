"""S0289-16。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0289'
B=K+'-16'
BASE='b04ba8b039f1083d598977a3e915e6f0f913bdc1'
FP='bf7b9bff0ada787c5ec627269b3c03e26759a9ce643d2f89aa8a967dc5642402'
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
    assert sorted(hits)==[('2565','1'),('2753','1')],hits
    assert n==3523
    print('历史总集',n)
def build(v,p,stage=None,all_files=False):
    def old(f):return subprocess.check_output(['git','-C',str(p),'show',BASE+':'+f])
    def rows(f):return [z for z in parse(old('sources/'+f+'.csv'))if z['编号']==K]
    jobs={z['编号']:z for z in parse(old('production/list.csv'))}
    cat={z['编号']:z for z in parse(old('sources/cloud/catalog.csv'))}
    prior={K,K+'-01',K+'-02',K+'-03',K+'-05',K+'-06',K+'-08',K+'-23',K+'-26',K+'-28',K+'-30'}
    keys=(K,'闲逛','河源街','鸭脖','梁逸峰','足疗','冯译漫','张随便','韦春花','精文组','苗力摩','大排档','休假券','随大林','这随便','532528782','532529408','精神文明工作协调小组','休假票',FP[:12])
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
    relevant=[ann[0]]+parts[13:19]+[parts[26]]
    assert all(stamp(x)<stamp(y)for x,y in zip(relevant,relevant[1:]))
    for r,m in zip(relevant,['目录第33及35行','探病，未选','闭馆，未选','本选，早餐至换店','本选，另店至离街','新案，未选','两处三星待核，未选','此前已选，回述当日所见']):
        sequence.append([K,r['发文号'],r['楼层'],r['日期'],r['分区'],r['顺序'],r['分件名'],m,r['分件 SHA-256'],r['阅读地址']])
    assert not any(z['分件']in ('16','17')for z in rows('cloud/edits-013'))
    coverage=[['母号','原序','题名','发文号','母起行','母止行','013分件SHA256','选本','去向','来源']]
    for n,(c,q,r)in enumerate(zip(ch,idx,parts),1):
        assert c['发文号或分区']==q['发文号']==r['发文号']and c['题名']==q['存件题名']==r['分件名']
        assert c['原分件SHA256']==r['分件 SHA-256']
        pick={1:K+'-01',2:K+'-02',6:K+'-06',7:K+'-06',8:K+'-08',9:K+'-08',10:K+'-08',23:K+'-23',24:K+'-23',25:K+'-23',3:K+'-03',4:K+'-03',5:K+'-05',16:B,17:B,26:K+'-26',27:K+'-26',28:K+'-28',29:K+'-28',30:K+'-30'}.get(n,'')
        if n in [1,2,5]:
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
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章'
        toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
        assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='这随便'
    else:
        root=p/'sources/cloud';folder=root/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(root/'chapters-470.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(root/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['署名']=='这随便'and entry['分类']=='A'
    raw=whole.read_bytes();s=raw.decode()
    a=dict(enumerate(s.splitlines(),1109))
    pieces=[(folder/f'{n:03}.txt').read_bytes() for n in [1,2]]
    assert b''.join(pieces)==raw and sha(raw)==FP and len(raw)==19006 and len(norm(s))==5275
    assert len(toc)==2 and len(a)==231 and len(set(q for q in a.values()if q))==116
    assert all(not a[i]if i%2==0 else a[i] for i in a)
    assert len(''.join(s.split()))==6263 and not re.search(r'[*＊□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert all(q.count('“')==q.count('”')and q.count('‘')==q.count('’') for q in a.values())
    assert s.count('“')==140 and s.count('‘')==1
    assert [i for i,r in a.items()if re.search('唱|乐队|歌|音乐|曲子|哼',r)]==[1291]
    assert [(m.start()+1,m.end()) for m in re.finditer('“[^”]*”',a[1291])]==[(1,17),(54,58),(83,95)]
    assert a[1291][12:14]=='……'and '哼着'in a[1291]and '改口'in a[1291]
    assert pieces[0].endswith(bytes([10,10]))
    for i,(start,end) in enumerate([(1,124),(125,231)]):
        c=ch[15+i];r=pieces[i]
        assert sha(r if i else r[:-1])==c['原分件SHA256']==c['整理SHA256']
        assert list(toc[i].values())==[B,str(i+1),c['题名'],str(start),str(end),c['整理字符'],sha(r),c['来源']]
        assert len(r.splitlines())==end-start+1 and len(''.join(r.decode().split()))==int(c['整理字符'])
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
                assert shared in '我们的元老院精神文明工作协调小组办公室副主任专员正厅级张随便'
                repeats.append([B,k,i,j,m,'张随便的职衔、姓名或职衔前缀',sha(shared)])
    citations=[['选本','母行','对读号','作品','署名','对读段起行','对读段末行','本选偏移0基','对读偏移0基','归一连续字数','同文字串SHA256','对读稿SHA256','原址']]
    assert len(norm(''.join(a[i]for i in range(1109,1149))))==853
    assert len(norm(a[1149]))==154
    for k,limits in [('2565',(137,62)),('2753',(51,26))]:
        d=old('sources/cloud/text/'+k+'/manuscript.txt')
        assert sha(d)==cat[k]['存本SHA256']
        z=norm(d.decode())
        pos=[i for i,r in enumerate(d.decode().splitlines(),1) for _ in norm(r)]
        assert len(pos)==len(z)
        mm=[]
        for j in range(len(z)-14):
            for i in starts.get(z[j:j+15],[]):
                if i and j and text[i-1]==z[j-1]:continue
                m=15
                while i+m<len(text)and j+m<len(z)and text[i+m]==z[j+m]:m+=1
                assert 853<=i and i+m<=1007
                mm.append((i,j,m))
        mm=sorted(mm)
        assert (len(set(t for i,j,m in mm for t in range(i,i+m))),max(m for i,j,m in mm))==limits
        for i,j,m in mm:
            citations.append([B,1149,k,cat[k]['作品'],cat[k]['署名'],pos[j],pos[j+m-1],i,j,m,sha(text[i:i+m]),sha(d),cat[k]['来源']])
    receipts=[['项目表','SHA256','题名及发文等检索命中数']]
    checkstars=[['原号','九辑或同源分件','行','列','该行SHA256','分件SHA256','判断']]
    if str(v)!='-':
        f=v/'cloud/013'/K
        mother=(f/'02 整理正文.txt').read_bytes()
        assert sha(mother)==M
        assert b''.join(mother.splitlines(True)[1108:1339])==raw
        assert len(norm(b''.join(mother.splitlines(True)[:1108]).decode()))==35821
        assert norm(mother.decode())[35821:41096]==text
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
        inv={e[1]:v/'library'/fn for fn,e in json.loads((v/'inventory/library.json').read_text()).items()if fn.endswith('.txt')and e[2]=='plain'}
        hits=[];count=0
        for h,path in inv.items():
            if '官坛'not in str(path.relative_to(v))or path.parent.name!='分件':continue
            count+=1;data=path.read_bytes()
            assert sha(data)==h
            k=path.parent.parent.name.split()[0]
            for i,line in enumerate(data.decode('utf-8-sig').splitlines(),1):
                for m in re.finditer(r'(?<![*])[*]{3}(?![*])',line):
                    hits.append([k,path.name[:3],i,m.start()+1,sha(line),h,'感叹位' if k==K and path.name[:3]=='015'else '同一人语义待核'if k==K else '异作，仅比较星数'])
        assert sorted(x[0] for x in hits)==[K,K,K,'S0358']
        assert count==1764,count
        checkstars+=sorted(hits)
        assert a[1527].count('***')==a[1535].count('***')==1
        assert '生活秘书'in a[1527] and '枕边人'in a[1535]
        if all_files:total(v,raw)
    elif all_files:raise ValueError('--all 需要私存')
    lines=[['母号','原序','发文号','013行','原楼行','选本行','首位','范围说明','行SHA256','来源']]
    marks={
        951:('床尾','此前探病'),1015:('跑路','此前另场谈话结束'),1017:('芳草地','第15题另访校园'),1045:('***','上一题语气词位置，不能类推人名'),1107:('闭馆','上题结束'),
        1109:('早饭','询问调查进度'),1111:('保密','未透露调查细节'),1113:('刚出院','随大林出院，与探病有别'),1117:('休假票','苗力摩提出当日出游'),1121:('河源街','确定目的地'),1129:('大家都去','三人同行'),1133:('商业街','先逛街旁商业街'),1135:('书店','进店'),1147:('中外励志故事','书名'),1153:('笑话集','随大林在读'),1157:('付了钱','结账'),1159:('出了书店','转至茶馆'),1161:('大排档','入店'),1163:('麻辣鸭脖','点单'),1169:('卷油条','与1219不同客人点餐，不能直接统一'),1177:('毛豆','餐中交谈'),1183:('花生','食物有问题'),1185:('老鼠头','提出疑问'),1193:('鸭脖','店员辩解'),1199:('老鼠','争执'),1207:('警察','警方到场'),1209:('咽了下去','证物消失'),1217:('免单','掌柜解释'),1219:('架油条','警察点单'),1221:('赶出去','被赶离'),1225:('没付钱','争执告终'),1227:('休假券','提议换地方吃饭'),1231:('跟着二人','转场，不能在此切断'),
        1233:('这家店','承接换店'),1235:('香翅捞饭','评价新店'),1239:('鸡汤泡粉丝','答复'),1247:('逛街','结束斗嘴'),1249:('工作','熟悉街区的原因'),1251:('供销社','店铺比较'),1257:('体察民情','另择去处'),1259:('后门','进入另一家店'),1267:('监测','解释监测'),1273:('韦大娘','店中见闻'),1279:('丈夫','身世交代'),1283:('韦春花','回答姓名'),1289:('梁逸峰','相遇'),1291:('梁逸峰','第1至17位古诗引语，54至58及83至95位改口，依原文读，不作演唱'),1297:('梅开二度','另有人出门'),1307:('今天就这样','将离店'),1309:('足疗券','临时续行程'),1315:('足疗','结束评价'),1323:('快走出','将离街'),1327:('冯译漫','偶遇'),1329:('从河源街里走出来','相遇位置'),1333:('自由','不听解释'),1337:('没有任何关系','径直离开'),1339:('消失','本次行程止'),
        1341:('一大早','另起报案'),1527:('***','时袅仁提及前雇主'),1533:('监护人','另提责任人，未证同人'),1535:('***','回指同一女子过往关系，缺名未解'),1541:('这个问题','处置难题未解'),2337:('河源街','第27题另述此次相逢'),2343:('书店','第27题追叙书店查访')}
    for i in sorted(set(range(1109,1340,2))|set(marks)):
        if i not in a:continue
        line=a[i]
        key,why=marks.get(i,('','叙述或对白原段'))
        assert key in line,(i,key)
        j=line.index(key)+1
        q,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        lines.append([K,q['顺序'],q['发文号或分区'],i,i-int(q['起行'])+1,i-1108 if 1109<=i<=1339 else '',j,why,sha(line),q['来源']])
    trials=[['编号','母稿行','分章','分章行','首位','原字','备读','依据（编辑判断）','原行SHA256','校样行SHA256','原分章SHA256','校样分章SHA256','校样全篇SHA256','回退全篇SHA256']]
    for i,x,y,reason in [
        (1147,'无可奈何得','无可奈何地','作走到一边的状语'),
        (1159,'少一些最后','少一些。最后','茶馆转场前停顿'),
        (1161,'有人是不是','有人时不时','环境描写，并非问句'),
        (1161,'极为安干净','极为干净','卫生纸及环境对比，安疑衍字'),
        (1193,'说；','说：','店小二说话的引语提示'),
        (1207,'看到有这里','看到这里','地点状语前疑衍有'),
        (1213,'追问到','追问道','警察接问，同音'),
        (1217,'这座客人','这桌客人','同席三人，座也可能按座位理解'),
        (1219,'大饼架油条','大饼夹油条','1169点餐有卷字，不同人点餐，不按前句强改'),
        (1239,'回到，','回道，','回应随大林'),
        (1247,'对着附近','对这附近','熟悉地点，同音'),
        (1249,'是基见不得人','是见不得人','后文复说见不得人，也可能是基本的省讹'),
        (1251,'感叹到','感叹道','说话标识'),
        (1253,'打款们','大款们','论花销和排场，指人'),
        (1259,'不会不会','不会','不易发现后门，亦可作复起'),
        (1281,'劝任从良','劝人从良','回应前文身世'),
        (1291,'一机灵','一激灵','突然见熟人，语境相符'),
        (1291,'走出来门','走出了门','有女子搀扶，离店'),
        (1323,'修养','休养','1113刚出院，保留原字')]:
        n=int(i>=1233);r=i-(1233 if n else 1109)
        j=a[i].index(x)+1
        q=pieces[n].decode().splitlines(True);z=q[r]
        assert z.startswith(x,j-1)and z.rstrip('\n')==a[i]
        q[r]=trial=z[:j-1]+y+z[j-1+len(x):]
        tmp=pieces[:];tmp[n]=''.join(q).encode()
        q[r]=trial[:j-1]+x+trial[j-1+len(y):]
        restored=tmp[:];restored[n]=''.join(q).encode()
        assert b''.join(restored)==raw
        trials.append([B,i,n+1,r+1,j,x,y,reason,sha(a[i]),sha(trial.rstrip('\n')),sha(pieces[n]),sha(tmp[n]),sha(b''.join(tmp)),sha(b''.join(restored))])
    out={'stroll-citations':citations,'stroll-repeats':repeats,'stroll-events':sequence,'stroll-lines':lines,'stroll-readings':trials,'stroll-coverage':coverage}
    if str(v)!='-':out.update({'stroll-receipts':receipts,'stroll-signs':checkstars})
    return out
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('private',type=Path);q.add_argument('public',type=Path)
    q.add_argument('candidate',type=Path,nargs='?');q.add_argument('--all',action='store_true')
    args=q.parse_args()
    for k,table in build(args.private,args.public,args.candidate,args.all).items():
        with Path(__file__).with_name(k+'-470.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        if str(args.private)=='-'and k=='stroll-lines':expected=expected[:1]+[r for r in expected[1:] if r[5]]
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
