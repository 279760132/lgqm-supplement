import csv,html,re,hashlib,json,unicodedata,subprocess,gzip
from pathlib import Path
K='N0004';CHILD='N0004-52'
AUTHOR='表情生动泰瑞尔'
NAME='写一个同人 宣传向 平民元老向·下一代的问题与家庭生活'
REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
FILE='content/beichao/724328.md'
PLAN=[(52,11057264,4854,4856,4948,4603,4695),(53,11115225,5102,5106,5122,4697,4755),(54,11115760,5126,5130,5232,4757,4861)]
HASH='b5840da6153cf1a578a5b01bf31b47d45fe19e95a69d0f51787d0118f84d117a'
PATCH={4647:'“”',4649:'“”“”',4651:'“”“”',4671:'“”“”',4683:'“”“”',4689:'“”“”',4691:'“”',4709:'“”“”“””',4725:'',4787:''}
def url(a,b):return f'https://github.com/lzjluzijie/beichao/blob/{REV}/{FILE}#L{a}-L{b}'
def original(private):
    x=private/'library/临高启明同人底稿续校/续补/N0004 写一个同人 宣传向 平民元老向/04 主线待补.txt'
    b=x.read_bytes();assert sha(b)==HASH
    return [b'']+b.splitlines(keepends=True)
def patch(i,z):
    if i not in PATCH:return z
    it=iter(PATCH[i])
    u=re.sub(r'[“”]',lambda m:next(it,''),z.decode())
    assert next(it,None) is None and u!=z.decode()
    return u.encode()
def rebuild(private):
    data=original(private)
    return [b''.join(patch(i,data[i])for i in range(x,y+1))+(b'\n'if h<54 else b'')for h,_,j,a,b,x,y in PLAN]
def directory(pieces):
    start=1
    for j,(v,(_,_,head,a,b,x,y))in enumerate(zip(pieces,PLAN,strict=True),1):
        end=start+len(v.splitlines())-1
        yield [CHILD,j,v.decode().splitlines()[0],start,end,count(v),sha(v),url(head,b)]
        start=end+1
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def count(v):return len(''.join(v.decode().split()))
def write(p,data):
    with p.open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(data)
def fields(rows):return [list(r.values())for r in rows]
def same(rows,reference):assert [list(map(str,z))for z in rows]==fields(reference)
def longest(s,y):
    # 二分寻找最长连续匹配，返回归一字符偏移，不输出正文。
    def match(m):
        if not m:return 0,0
        pos={}
        for i in range(len(s)-m+1):pos.setdefault(s[i:i+m],i)
        for j in range(len(y)-m+1):
            at=pos.get(y[j:j+m])
            if at is not None:return at,j
        return None
    top=min(len(s),len(y),16)
    if top==0:return 0,0,0
    lo=0
    while match(top):
        lo=top;top*=2
    while lo+1<top:
        mid=(lo+top)//2
        if match(mid):lo=mid
        else:top=mid
    a,b=match(lo)
    return a,b,lo
def project(body,private):
    import collections,bisect
    lib=private/'library/临高启明同人底稿总集'
    archive=read(lib/'底稿索引.csv')
    s=norm(body.decode());bounds=[];total=0
    for u in body.decode().splitlines():
        total+=len(norm(u));bounds.append(total)
    assert total==len(s)
    hits={s[i:i+8]for i in range(len(s)-7)}
    stats=collections.defaultdict(lambda:[0,0,0,0])
    result=[]
    for r in archive:
        k=r['卷号'];stats[k][0]+=1
        if not r['文件']:continue
        b=(lib/r['文件']).read_bytes()
        assert sha(b)==r['SHA256']
        stats[k][1]+=1
        y=norm(b.decode('utf-8-sig'))
        if not any(y[i:i+8]in hits for i in range(0,len(y)-7,8)):continue
        a,z,m=longest(s,y)
        if m<15:continue
        result.append([CHILD,k,r['原序'],r['篇名'],a,z,m,bisect.bisect_right(bounds,a)+1,bisect.bisect_right(bounds,a+m-1)+1,sha(s[a:a+m].encode()),sha(b)])
        stats[k][2]+=1;stats[k][3]=max(stats[k][3],m)
    return result,stats
SAME={'N0004':'番外，主角秦夕弦','N0004-13':'十三至十八，澄迈战时宣传','N0004-24':'二十四、二十五，初到广州','N0004-55':'五十五至五十九，江南宣传战','2377':'同署，广州火葬舆论','2592':'代序、毛泽东两则及狼牙山五壮士，项目音频四集','S0817':'纪念夸克琼，项目音频一集','2841':'单发稿，另核修订稿对应的2014原序58','2460':'伊瑞尔的日记五题','2460-25':'天津议和六章','2460-30':'回到临高至终于当选十题','S0835':'同人名，祭孔讲话','2349':'交叉署名线索，崔道长质询会','2140':'交叉署名线索，另选','2140-00':'交叉署名线索，另选','2014/58':'2841对应的既制修订本《艾斯爱慕》'}
PRIVATE={'2460-25':'080','2460-30':'082','2841':'040','S0835':'078'}
def vs(s,k,v):
    y=norm(v.decode('utf-8-sig'));a,b,m=longest(s,y)
    return [CHILD,k,sha(v),len(y),a,b,m,sha(s[a:a+m].encode()),SAME[k]]
def compact(text):return ''.join(text.split())
def parse(raw):
    text=re.sub(r'<i class="pstatus">.*?</i>','',raw)
    return compact(html.unescape(re.sub(r'<[^>]+>','',text)))
def threads(path):
    with gzip.open(path,'rb')as fh:
        for line in fh:
            if b'724328'in line:
                doc=json.loads(line)
                if str(doc['tid'])=='724328':return {int(r['pid']):r for r in doc['posts']}
    raise ValueError('缺北朝724328')
def northdata(root):
    b=subprocess.check_output(['git','-C',root,'show',REV+':'+FILE])
    return [b'']+b.splitlines(keepends=True)
def dig(text):return sha(compact(text).encode())
def marks(text):return ''.join(re.findall('[“”]',text))
def qrow(i,v,w):
    why='对话引号方向'if i<4709 else {4709:'家书始于4703，末引号改右',4725:'括注内冒号后直说，去孤右引号',4787:'角色名后直说，去末孤左引号'}[i]
    j=i-4602
    return [CHILD,i,j,marks(v.decode()),marks(w.decode()),sha(v),sha(w),why]
def extra(root,pk):
    if pk in PRIVATE:return (root/'cloud'/PRIVATE[pk]/pk/'02 整理正文.txt').read_bytes()
    if pk=='2014/58':
        lib=root/'library/临高启明同人底稿总集'
        r,=[r for r in read(lib/'底稿索引.csv')if r['卷号']=='2014'and r['原序']=='58'and r['篇名']=='艾斯爱慕']
        b=(lib/r['文件']).read_bytes();assert sha(b)==r['SHA256']
        return b
    raise KeyError(pk)

D=Path(__file__).resolve().parent
H='d88a8cb6d94796477c8667d5827fa281c828ba610bc22a7e3955d4771919593e'
def verify(v,p,o=None,d=None,all_files=False,north=None,raw=None):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    def sel(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        z,=sel(path,k);return z
    src=read(D/'family-sources-256.csv','ce205d50f9409d900566c7b7689a0ded29e165e7ab8c16cc02807f405a98eeaa')
    edits=read(D/'family-quotes-256.csv','5eeffe2dacb02aee8d2a44e3402811931473c17417b7bc5fd81927348daea65f')
    related=read(D/'family-project-256.csv','df518e7f1df32d3b088f7f5df09c8ec293cfb543420879ed36dd4fabde116597')
    production={r['编号']:r for r in read(p/'production/list.csv')}
    if d is None or str(d)=='-':
        root=c/'text'/CHILD;dest=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        chapter_rows=sel(c/'chapters-256.csv')
        for table in ['ready.csv','catalog.csv']:
            item=one(c/table)
            assert item['存本SHA256']==H and item['署名']==AUTHOR and item['分类']=='A'
        assert one(c/'text/index.csv')['选本SHA256']==H
        assert production[CHILD]['版本指纹']==H[:12]
    else:
        root=Path(d);dest=root/'分章';b=(root/'02 整理正文.txt').read_bytes()
        chapter_rows=read(root/'目录.csv')
        assert one(root/'来源与校记.csv')['存本SHA256']==H
    pieces=[(dest/f'{i:03}.txt').read_bytes()for i in range(1,4)]
    assert len(list(dest.glob('*.txt')))==3
    assert b''.join(pieces)==b and sha(b)==H and count(b)==9322
    same(directory(pieces),chapter_rows)
    s=norm(b.decode());lines=[b'']+b.splitlines(keepends=True)
    assert len(s)==7724 and len(lines)==260 and sha(s.encode())=='428122a26dbb1e497653e546a4f6861dad51ec9d4e75cbdea7627d709464a0ae'
    assert lines[111].decode().startswith('附录 朱家妹子')and lines[157].decode().strip()=='（一下内容来自于历史的天空 亮剑 以及日常生活改编）'
    assert [lines[i].strip()for i in (171,181)]==[b'Cut1',b'Cut2']
    assert not re.search('[＊*□�]',b.decode())
    for q in pieces:
        for lr in ['“”','（）','《》']:
            balance=0
            for ch in q.decode():
                balance+=(ch==lr[0])-(ch==lr[1])
                assert balance>=0
            assert balance==0
    assert [(r['编号'],int(r['原章']),int(r['发文PID']))for r in src]==[(CHILD,x,y)for x,y,*_ in PLAN]
    assert [int(r['旧主线行'])for r in edits]==list(PATCH)
    for r in edits:
        w=lines[int(r['选本行'])]
        assert marks(w.decode())==r['校后引号序列']and sha(w)==r['校后行SHA256']
    assert [r['对照号']for r in related]==list(SAME)
    assert all(k in production for k in SAME if k!='2014/58')
    assert production['2592']['已生成音频']==production['S0817']['已生成音频']=='是'
    for r in related:
        k=r['对照号']
        if k in PRIVATE or k=='2014/58':
            if str(v)=='-':continue
            z=extra(v,k)
        else:z=(c/'text'/k/'manuscript.txt').read_bytes()
        same([vs(s,k,z)],[r])
    old=None
    if str(v)!='-':
        old=original(v)
        assert rebuild(v)==pieces
        assert old[4601] and old[4863].decode().startswith('五十五 江南宣传攻略前夕')
        same([qrow(i,old[i],patch(i,old[i]))for i in PATCH],edits)
        assert all(patch(i,old[i])==lines[i-4602]for i in range(4603,4862))
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            data=(rec/name).read_text()
            assert not any(w in data for w in '下一代的问题 秦瑞雨 朱徽钰 朱徽钰的信 秦兰德 秦洛宁 具体生活cut 表情生动泰瑞尔 平民元老向 宣传向 N0004'.split()),name
        assert any(x['卷号']=='2014' and x['分P']=='58' and '艾斯爱慕'in x['标题']for x in read(rec/'逐集视频.csv'))
        if all_files:
            hits,stats=project(b,v)
            assert not hits and sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    n=northdata(north)if north else None
    threads_data=threads(raw)if raw else None
    for v0,r,(chapter,pid,h,a,end,x,y)in zip(pieces,src,PLAN,strict=True):
        assert sha(v0)==r['选本分章SHA256'] and r['来源']==url(h,end)
        fp=r['三见证去空白SHA256']
        if old:
            orig=b''.join(old[x:y+1])
            assert sha(orig)==r['旧主线范围SHA256']and dig(orig.decode())==fp
            assert norm(orig.decode())==norm(v0.decode())
        if n:
            assert n[h].decode().strip()==AUTHOR+' 于 '+r['原发时间']+' 发表了：'
            assert sha(b''.join(n[h:end+1]))==r['北朝带头范围SHA256']
            assert dig(b''.join(n[a:end+1]).decode())==fp
            assert n[end+2].strip()==b'---------'
        if threads_data:
            post=threads_data[pid]
            assert post['post_time']==r['原发时间'] and sha(post['content'].encode())==r['发文HTML字段SHA256']
            assert sha(parse(post['content']).encode())==fp
    print('N0004-52 3件9322字，10行校引号。核验通过。', '档案重建'if old else '公开稿', '北朝原页'if n else '', 'PID原件'if threads_data else '', '总集3523件'if all_files else '')
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原库占位 [分书目录]]。纯公库用 - .，私库可加 --all 重扫总集。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true');args.add_argument('--north',type=Path);args.add_argument('--threads',type=Path)
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all,a.north,a.threads)
