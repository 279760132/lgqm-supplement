"""只读复验四页、三组跨号关系及第309批B/C存稿。"""
from pathlib import Path
from urllib.parse import quote
import argparse,csv,difflib,hashlib,io,json,re,subprocess,unicodedata

if not __debug__:raise SystemExit('请打开断言')
HERE=Path(__file__).resolve().parent
P='bfccf7be366a37f876f39741b8d153138cff9ebb'
O='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
PAGES={1023:'蒸包局紧急通告',372:'澳宋宣传机器对欧洲艺术的影响',482:'揭发髡贼走狗、土豪劣绅袁老元',503:'杜旭宇元老的理论研究'}
def sha(b):return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def get(repo,ref,f):return subprocess.check_output(['git','-C',str(repo),'show',ref+':'+f])
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def wk(i,a,b):return f'https://github.com/lzjluzijie/lgqm/blob/{O}/data/wikitext/'+quote(PAGES[i]+'.txt')+f'#L{a}-L{b}'
def nt(t,a,b):return f'https://github.com/lzjluzijie/beichao/blob/{N}/content/beichao/{t}.md#L{a}-L{b}'
def raw(x,a,b):return '\n'.join(x[a:b+1])
def longest(x,y):return difflib.SequenceMatcher(None,norm(x),norm(y),autojunk=False).find_longest_match()

def pending(v,cat,units):
    targets={k:r['存本SHA256']for k,r in cat.items()if r['分类']in('B','C')}
    assert sum(cat[k]['分类']=='B'for k in targets)==56 and len(targets)==76
    pool={entry[1]:v/'library'/nm for nm,entry in json.loads((v/'inventory/library.json').read_text()).items()
          if entry[2]=='plain' and entry[1] in targets.values()}
    for f in (v/'cloud').glob('*/*/*.txt'):
        if f.parent.name in targets:pool[sha(f.read_bytes())]=f
    idx={}
    for key,t in units.items():
        s=norm(t)
        for i in range(len(s)-14):idx.setdefault(s[i:i+15],set()).add(key)
    for k,h in targets.items():
        if k=='S0261':
            d=next((v/'library').glob('*/分书/S0261 */分件'))
            files=sorted(d.glob('*.txt'))
            assert len(files)==18
            files[6]=v/'cloud/085/S0261/007 校后.txt'
            b=b'\n'.join(f.read_bytes() for f in files)
        else:b=pool[h].read_bytes()
        assert sha(b)==h
        s=norm(b.decode('utf-8-sig'))
        assert not any(s[j:j+15] in idx for j in range(len(s)-14)),k
    return sha(''.join(f'{k} {targets[k]}\n'for k in sorted(targets)))

def tables(v,p,o,n,base=None):
    if base is None:base=v/'cloud/311'
    def old(path):return read(get(p,P,path))
    def cloud(name):return old('sources/cloud/'+name+'.csv')
    cat={r['编号']:r for r in cloud('catalog')}
    prod={r['编号']:r for r in old('production/list.csv')}
    wiki={i:['']+get(o,O,'data/wikitext/'+name+'.txt').decode().splitlines()for i,name in PAGES.items()}
    north={i:['']+get(n,N,f'content/beichao/{i}.md').decode().splitlines()for i in (678140,552996,552677)}
    texts={k:(base/k/'02 整理正文.txt').read_bytes()for k in ['S0937','S0938','S0939','S0940']}
    data={k:['']+b.decode().splitlines()for k,b in texts.items()}
    for k in ['S0849','S0850','S0873']:
        texts[k]=get(p,P,f'sources/cloud/text/{k}/manuscript.txt')
    for k,seq in [('2110','016'),('S0874','104')]:
        texts[k]=(v/f'cloud/{seq}/{k}/00 存本.txt').read_bytes()
    for k in ('2110','S0873','S0874','S0849','S0850'):
        assert sha(texts[k])==cat[k]['存本SHA256'] and sha(texts[k]).startswith(prod[k]['版本指纹'])
        assert prod[k]['已生成音频']==('是'if k in ('S0849','S0850')else '未见')
    # 逐柱对照，旧页和北朝文本截取行内换行统一LF，末行不附换行。
    matches=[]
    def add(k,page,a,b,tid,c,d,what,selection):
        x=raw(wiki[page],a,b)
        y=raw(north[tid],c,d)
        match=longest(x,y)
        matches.append(dict(编号=k,目录序=page,旧页起=a,旧页止=b,北朝帖=tid,北朝起=c,北朝止=d,选本范围=selection,
          旧页归一首位=match.a+1 if match.size else '',北朝归一首位=match.b+1 if match.size else '',最长同文=match.size,
          旧页截段SHA256=sha(x),北朝截段SHA256=sha(y),项目选本SHA256=sha(texts[k]),判断=what,旧页=wk(page,a,b),北朝=nt(tid,c,d)))
    b=north[678140]
    assert b[122].startswith('何处轻尘 ') and '必须旗帜鲜明地反对动乱' in b[126]
    assert data['S0937'][7]==wiki[1023][44]
    assert tuple(longest(wiki[1023][44],raw(b,130,132)))==(63,70,45)
    assert len(norm(b[130]))==81
    add('S0937',1023,44,44,678140,130,132,'与何处轻尘另一社论共用措辞，跨两段，非已制两篇','第7行')
    for k,a,z in [('S0849',84,102),('S0850',172,174)]:
        rr,=[q for q in cloud('replies-086')if q['编号']==k and q['类别']=='正文']
        assert (rr['原帖'],rr['首行'],rr['末行'])==('678140',str(a),str(z))
        assert norm(texts[k].decode())==norm(raw(b,a,z))
        assert longest(raw(wiki[1023],40,50),raw(b,a,z)).size<15
        add(k,1023,40,50,678140,a,z,'同帖异楼，项目音频记录为是；未覆盖何处轻尘段','第086批选文')
    u=north[552996]
    assert u[10].startswith('红茶提督 ') and u[38].startswith('Scat ') and u[300].startswith('ws198 ')
    assert wiki[372][32:43:2]==u[12:23:2]==data['S0940'][1::2]
    add('S0940',372,32,42,552996,12,22,'作者六段逐字相同，不含回帖','第1至11行')
    for k,a,z,i in [('S0873',47,48,40),('S0874',53,53,302)]:
        x=norm(raw(wiki[372],a,z)); y=norm(texts[k].decode())
        assert x==norm(u[i])
        if k=='S0873':
            assert x[130]=='到' and x[:130]+'道'+x[131:]==y and len(x)==151
            reason='Scat原回帖，选本归一131位校到为道，沿104编辑判断'
        else:
            assert x==y and len(x)==59
            reason='ws198原回帖，沿原资料编号'
        add(k,372,a,z,552996,i,i,reason,'原选本全件')
    q=north[552677]; assert q[10].startswith('汉家天子使 ')
    e=['']+texts['2110'].decode().splitlines()
    t=(v/'cloud/186/对照/2110-传单.txt').read_text().splitlines()
    assert len(t)==9
    changes=cloud('pamphlet-186')
    assert len(changes)==5
    for j in range(9):
        a=41+j*2;c=24+j*2;i=11+j*2
        one=wiki[482][a].replace("'''",'')
        assert t[j]==one and q[c]==e[i]
        assert (one==e[i])==(i not in (19,25))
        diffs=[(u+1,r-u,s+1,b-s)for typ,u,r,s,b in difflib.SequenceMatcher(None,e[i],one,autojunk=False).get_opcodes() if typ!='equal']
        prior=[x for x in changes if int(x['旧卷行'])==i]
        assert diffs==[tuple(int(x[k])for k in ('旧起列','旧长度','新起列','新长度'))for x in prior]
        for x in prior:
            assert x['传单段SHA256']==sha(one) and x['原段SHA256']==sha(e[i])
        add('2110',482,a,a,552677,c,c,'与186传单相同，旧卷'+(f'有{len(prior)}处异文' if prior else '逐字同'),'旧卷第'+str(i)+'行')
    scans=[];units={}
    forum=list(csv.reader((v/'library/临高启明同人底稿总集/核对/论坛备份全目.csv').open(encoding='utf-8-sig')))
    for k,page,a,z,row,forumid in [
        ('S0937',1023,36,50,220,1028),('S0938',1023,55,135,220,1028),('S0939',503,35,53,735,508),
        ('S0940',372,32,42,866,377),('2110',482,41,57,756,487),('S0873',372,47,48,866,377),('S0874',372,53,53,866,377)]:
        r=forum[row-1];assert r[:2]==[str(forumid),PAGES[page]]
        txt=raw(wiki[page],a,z)
        units[k]=re.sub('<[^>]+>','',txt)
        if k in data:assert norm(units[k])==norm(texts[k].decode())
        scans.append(dict(编号=k,旧页序=page,来源=wk(page,a,z),旧页归一字数=len(norm(units[k])),选本SHA256=sha(texts[k]),备份目行=row,备份主题=r[1],备份目录位置=r[2],命中连续15字的待校数=0,命中连续15字的缺章数=0))
    fingerprint=pending(v,cat,units)
    for r in scans:r['对照76项清单SHA256']=fingerprint
    return {'pairs-311.csv':matches,'related-311.csv':scans}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ('private','public','original','north'):parser.add_argument(k,type=Path)
    parser.add_argument('--batch',type=Path,help='另指定第311批四个编号的共同上级目录')
    args=parser.parse_args()
    for name,rows in tables(args.private,args.public,args.original,args.north,args.batch).items():
        assert read((HERE/name).read_bytes())==[{k:str(t) for k,t in r.items()}for r in rows],name
        print(name,len(rows),'行一致')
