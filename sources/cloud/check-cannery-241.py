"""S0224 复核。参数为私存根目录、补遗根目录。不访问网络。"""
import argparse,csv,hashlib,io,json,re,subprocess,unicodedata
from pathlib import Path

if not __debug__:raise SystemExit('请启用断言')
HERE=Path(__file__).resolve().parent
BASE='e395363df54fdcbe6e510b69534a5c98247018c8'
K='S0224'
DIGEST='be8af1c57300b1cccca5376ad69ccb1be4df4a99a50147b5a9b16a67fed43b4f'
TITLE='文澜罐头厂的诞生'
AUTHOR='万鲸游'
def h(b):return hashlib.sha256(b.encode()if isinstance(b,str)else b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def parse(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(p):return parse(p.read_bytes())
def one(seq):
 item,=seq
 return item
def historical(p,name):return subprocess.check_output(['git','-C',str(p),'show',BASE+':'+name])
def project(v,p,cat,jobs,body):
    root=v/'records/audio'
    tables={path.name:read(path)for path in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(v.glob('*/*复核/成品排重.csv')))
    tables['旧排除']=read(one(v.glob('*/*十四辑/已制核查.csv')))
    tables['制作候选与排除']=[r for r in read(one(v.glob('*/*复核/制作候选与排除.csv'))) if r['安排']in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    assert len(tables)==10
    tables['历史总目']=parse(historical(p,'catalog.csv'));tables['云端目录']=list(cat.values());tables['制作总表']=list(jobs.values())
    audit=[['编号','项目范围','记录数','题名及指纹相关','另见账号字样行数','说明']]
    names={K:[TITLE,'文澜罐头厂','凌果儿','杨狮虎','奶奶嘀茶','thread10494','532552865',DIGEST[:12]]}
    for name,table in sorted(tables.items()):
        seq=[(r.get('编号',r.get('卷号','其他')),norm(str(r)))for r in table]
        for k,keys in names.items():
            auth=cat[k]['署名']
            hits=[j for j,t in seq if any(w in t for w in keys)]
            by=[j for j,t in seq if auth in t and not any(w in t for w in keys)]
            assert hits==([K]if name in ('制作总表','云端目录')else[])
            assert sorted(by)==(['S0016','S0215','S0244','S0263','S0290','S0508']if name=='云端目录'else[])
            audit.append([k,name,len(table),'、'.join(hits)or'无',len(by),'按题名、关键词、作者、人物、帖号及指纹'])
    return audit
def longest(s,t):
    low=0;high=min(len(s),len(t))+1
    while high-low>1:
        n=(high+low)//2;index={s[j:j+n] for j in range(len(s)-n+1)}
        if any(t[j:j+n]in index for j in range(len(t)-n+1)):low=n
        else:high=n
    return low
def verify(v,p):
    c=p/'sources/cloud';d=v/'cloud/042'/K
    cat={r['编号']:r for r in parse(historical(p,'sources/cloud/catalog.csv'))}
    jobs={r['编号']:r for r in parse(historical(p,'production/list.csv'))}
    assert cat[K]['署名']==AUTHOR and cat[K]['作品']==TITLE and cat[K]['分类']=='B'
    assert [jobs[K][x]for x in ['可开始制作','已生成音频','已制成视频','已上传B站']]==['待核','未见','未见','未见']
    audit=project(v,p,cat,jobs,None)
    body=(d/'02 整理正文.txt').read_bytes();raw=(d/'00 存本.txt').read_bytes()
    assert h(body)==cat[K]['存本SHA256']==DIGEST and len(''.join(body.decode().split()))==58625
    assert raw==(d/'对照/原存稿021.txt').read_bytes()
    assert h(raw)=='e47e1295f26c7dc90bbf0c30575c53652d3d60cd67772504bc36e223c89b1e15'
    a=['']+body.decode().splitlines();s=['']+raw.decode().splitlines()
    inv={x[1]:v/'library'/n for n,x in json.loads((v/'inventory/library.json').read_text()).items()if n.endswith('.txt') and x[2]=='plain'}
    from_catalog={k for k,r in cat.items()if r['署名']==AUTHOR}
    assert from_catalog=={'S0016','S0215','S0224','S0244','S0263'}and not cat['S0016']['存本SHA256']
    for k in ('S0244','S0263','S0215','2790','S0401'):
        sha=cat[k]['存本SHA256']
        f=next(q for q in [c/'text'/k/'manuscript.txt',inv.get(sha,v/'无'),*(v/'cloud').glob('*/'+k+'/*.txt')]if q.is_file()and h(q.read_bytes())==sha)
        t=norm(f.read_text());u=norm(body.decode());n=longest(u,t)
        sub={t[j:j+n]for j in range(len(t)-n+1)}
        matched=[str(j)for j,line in enumerate(a)if j and any(w[q:q+n]in sub for w in [norm(line)]for q in range(len(w)-n+1))]
        assert n=={'S0244':6,'S0263':6,'S0215':9,'2790':19,'S0401':27}[k]
        audit.append([K,k,1,'同署'if k in from_catalog else '异署','',f'项目音频{jobs[k]["已生成音频"]}，归一最长{n}字，042稿第{"、".join(matched)}行'])
    lib=one(v.glob('library/*官坛六辑'))
    def rows(path):return [r for r in read(path)if r['编号']==K]
    ind=rows(lib/'分件行号.csv')
    src=rows(lib/'分件及出处.csv')
    assert len(ind)==len(src)==40
    bk=one(rows(lib/'书目.csv'))
    old=(lib/bk['本地正文']).read_bytes()
    assert h(old)==bk['SHA256']=='025a38a895c74484be78abddebc8c25eaa4abc1e41b1c8cfb691031ce7e97618'
    b=['']+old.decode().splitlines()
    parts=rows(c/'chapters-042.csv');annex=rows(c/'annex-042.csv')
    assert parts==read(d/'目录.csv')and len(parts)==38
    files=[(d/f'分章/{j:03}.txt').read_bytes()for j in range(1,39)]
    assert b''.join(files)==body and len(a)==1276 and len(s)==len(b)==1288
    assert [r['SHA256']for r in annex]==[h((d/f'附录/{j:03}.txt').read_bytes())for j in range(1,12)]
    tips=rows(lib/'附加资源提示.csv')
    tips={t['发文号']for t in tips if t['位置']=='正文所在楼'}
    skipped=rows(lib/'遮字定位.csv')
    removed={int(r['分件']):int(r['正文行号'])for r in skipped}
    assert removed=={15:447,19:607,28:885,29:943,35:1187,38:1283}
    assert len({s[j]for j in removed.values()})==1 and all(len(s[j])==5 for j in removed.values())
    assert len({r['发文号']for r in src})==40
    chap=[['编号','章','题名','楼层','发文号','原提取行数','原未收范围','六辑标记行','042标记前行','042标记后行','六辑正文图标签数','附加资源提示','042起行','042止行','杨师傅','杨大哥','杨元老','杨广','杨颖','六辑分件SHA256','042分件SHA256','来源']]
    gaps=[['编号','章','发文号','原未收行','标记位置','042相邻行','后行是否次章','文字核查','原提取稿SHA256','来源']]
    cases={15:'第445行提引，447行接同章叙述',19:'603行提引，605行另起第二十章',28:'879行广播，881行两处引语及人物决定，883行就座点菜',29:'935行有长段发言，937行另起第三十章',35:'1177行回忆，1179行另起第三十六章',38:'1271行听觉提示，1273行回扣工业主题，1275行收束'}
    names=['杨师傅','杨大哥','杨元老','杨广','杨颖']
    for j,(x,y,z,f)in enumerate(zip(ind,src,parts,files),1):
        pid=x['发文号或章节号'];num=x['楼层或目录顺序'];link=x['来源']
        assert pid==y['发文号'] and num==y['楼层'] and link==z['来源']and link.endswith('#pid'+pid)
        assert x['次序']==y['顺序']==z['顺序']==str(j) and y['署名']==AUTHOR
        assert x['来源页图片标签数']=='0'and (pid in tips)==(j in (9,28,30,31))
        orig=(lib/x['相对路径']).read_bytes()
        assert h(orig)==x['分件 SHA-256']==y['分件 SHA-256'] and h(f)==z['SHA256']
        left,right=int(x['连续稿起行']),int(x['连续稿末行'])
        assert orig.decode().splitlines()==b[left:right+1]
        u,w=int(z['起行']),int(z['止行'])
        assert f.decode().splitlines()==a[u:w+1]
        info=list(map(int,re.findall('[0-9]+',y['校记'])))
        first,last=info[:2]
        assert first==1
        gap=before=after=marker=''
        if j in removed:
            start,end=info[2:]
            marker=removed[j];gap=f'{start}至{end}'
            assert marker==left+start-1 and right-left+1==last-(end-start)
            assert x['提取底本 SHA-256']not in inv
            after=marker-2*sum(n<marker for n in removed.values());before=after-2
            assert norm(a[before])==norm(s[marker-2])and norm(a[after])==norm(s[marker+2])
            assert (end==last)==(after==w+1)==(j in (19,29,35))
            gaps.append([K,j,pid,gap,marker,f'{before}、{after}','是'if end==last else '否',cases[j],x['提取底本 SHA-256'],link])
        else:assert len(info)==2 and right-left+1==last
        chap.append([K,j,z['分件名'],num,pid,last,gap,marker,before,after,0,'有'if pid in tips else'无',u,w,*[f.decode().count(k)for k in names],h(orig),h(f),link])
    assert set(tips)=={r[4]for r in chap[1:]if r[11]=='有'}
    assert all((lib/x['相对路径']).read_bytes()==(d/f'附录/{j:03}.txt').read_bytes()for j,x in enumerate(ind[38:],10))
    add=(d/'附录/011.txt').read_text()
    assert src[39]['发文号']=='532593990' and src[39]['楼层']=='311' and add[6:9]=='杨师傅' and add[19:22]=='杨狮虎'
    assert '杨狮虎'not in body.decode()and [body.decode().count(n)for n in names]==[201,9,4,5,2]
    assert a[339][3:5]==a[1125][60:62]=='杨广' and a[339][44:47]=='杨师傅' and a[1125][55:60]=='机修组干部'
    assert a[351][19:22]==a[353][1:4]=='杨大哥'and a[351][24:27]=='杨师傅'
    assert a[683][36:38]==a[997][33:35]=='杨颖'and a[997][29:32]=='杨师傅'
    assert a[963].startswith('杨师傅')and a[965][25:32]=='罐头厂的杨元老'and a[983].startswith('杨师傅')
    assert a[995][58:60]=='图纸'and a[995][61:63]=='照片'
    assert [(i+1,t)for i,t in enumerate(a[881])if t in '“”']==[(50,'“'),(59,'”'),(103,'“'),(114,'”')]
    assert a[881][100:102]=='只好'and a[881][114:]=='了。'and a[883][15:17]=='点菜'
    assert a[889][20:22]=='广告' and a[889][28:32]==a[865][7:11]==a[1161][26:30]=='奶奶嘀茶'
    assert a[1177][80:82]=='母亲'and a[1177][90:92]=='她说' and a[1177][96]=='“' and a[1177][103]=='”'
    assert a[1273][6:8]=='工业'and a[1273][49:51]=='工业'
    def delta(left,right):
        assert len(left)==len(right)and all(len(x)==len(y)for x,y in zip(left,right))
        return sum(x!=y for x,y in zip(left,right)),[(m,n)for x,y in zip(left,right)for m,n in zip(x,y)if m!=n]
    cnt,first=delta(b,s)
    assert cnt==29 and len(first)==39 and all(x in '“”'and y in '“”'for x,y in first)
    filtered=[t for j,t in enumerate(s)if j not in removed.values() and j-1 not in removed.values()]
    cnt,second=delta(filtered,a)
    assert cnt==60 and len(second)==133 and sum(x in '“”' and y in '“”'for x,y in second)==130
    assert all(x in '“”'and y in '“”'or x in '：:'and y=='。'for x,y in second)
    stack=[];pairs=[];opening='“‘（《';closing='”’）》'
    for i,t in enumerate(a):
        for j,ch in enumerate(t,1):
            if ch in opening:
                assert all(e[0]!=ch for e in stack)
                stack.append((ch,i,j))
            if ch in closing:
                x,m,n=stack.pop()
                assert opening.index(x)==closing.index(ch)
                pairs.append((x,m,n,i,j))
    assert not stack
    assert [sum(r[0]==c for r in pairs)for c in opening]==[347,12,11,13]
    assert [(u,w)for _,u,_,w,_ in pairs if u!=w]==[(63,71),(81,83)]
    return [('cannery-map',chap),('cannery-gaps',gaps),('cannery-project',audit)]
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('private','public'):ap.add_argument(k,type=Path)
    args=ap.parse_args()
    for name,rows in verify(args.private,args.public):
        with (HERE/(name+'-241.csv')).open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows]
    print('S0224 第042批38章、11项附录、6处标记和383组标点核合，维持B')
