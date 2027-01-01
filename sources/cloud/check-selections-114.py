"""离线核对2278分题选段、四处分章、引唱位置和历史合选范围，不写入文件。"""
from pathlib import Path
import hashlib,subprocess,csv,io,re,unicodedata,difflib,sys
from collections import Counter
WK='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PR='bc991e31c56c43112a0ede18f6d72626c65d6214'
TITLE='在临高启明同人系列'
info={
 '2278-02':[(173,263,117,201,'大会之前开小会'),(270,483,203,409,'小会之后小小会')],
 '2278-06':[(695,746,575,623,'片段1：穿越不怕死，怕死不穿越')],
 '2278-06-02':[(751,894,625,745,'片段2：哥们几个打得不是麻将')],
}
def sha(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def git(repo,rev,path):return subprocess.check_output(['git','-C',repo,'show',rev+':'+path])
def pack(lines):return ('\n\n'.join(lines)+'\n').encode()
def raw(lines):return ('\n'.join(lines)+'\n').encode()
def clean(x):
    x=re.sub(r'<!--.*?-->','',x.strip())
    if x.startswith('<'):return ''
    return x.strip('=').strip()
def trim(i,s):
    if i==842:return s[:62]
    if 843<=i<=861:return ''
    if i==862:return s[:55]+s[71:]
    return s
def fix(i,x):
    if i in (185,191,193,195,704,710,712,714,716,720,726,728):
        chars=iter('“”'*3)
        x=''.join(next(chars)if c=='"'else c for c in x)
        if i in (704,714):x+='”'
    if i==375:x=x.replace('叫“狩猎”','叫‘狩猎’')
    if i==842:x+='。'
    return x
def check_quotes(lines):
    opened=[]
    for v in lines:
        assert '"'not in v
        for c in v:
            if c in '‘“（《(':opened.append(c)
            if c in '’”）》)':assert opened and opened.pop()==dict(zip('’”）》)','‘“（《('))[c]
    assert not opened
def selection(book,historical=None):
    b=git(book,WK,'data/wikitext/'+TITLE+'.txt')
    assert sha(b)=='2c8392691232e40e367a297e6bf06537392b75d47fc25d4ef75adaecc3cde5c5'
    t=['']+b.decode('utf-8-sig').splitlines()
    assert '纪事本末'in t[13] and '2848429'in t[14] and '书友090822170836354'in t[17]
    assert '118735083'in t[18]and '军事组战斗总结'in t[18]and '未完结'in t[27]
    assert t[842][62]=='，'and t[862][55]=='，'and t[862][71]=='。'
    assert {j for j in range(843,862)if clean(t[j])}==set(range(845,858,2))
    assert [sum(t[i].count(w)for i in range(751,895)if not 843<=i<=861)for w in ['周伟森','周韦森','吴子杰','吴子俊']]==[3,33,1,25]
    changes=[];files={};cuts=[(842,63,70),(845,1,0),(847,1,0),(849,1,0),(851,1,0),(853,1,0),(855,1,0),(857,1,0),(862,56,71)]
    positions=[(i,l,r or len(t[i]),sha(t[i][l-1:r or len(t[i])].encode()))for i,l,r in cuts]
    for k,seq in info.items():
        baseline=[];edited=[];store={}
        for no,(l,r,o,e,name)in enumerate(seq,1):
            part=[]
            for i in range(l,r+1):
                x=clean(trim(i,t[i]))
                if not x or i in (179,277):continue
                y=fix(i,x)
                assert norm(x)==norm(y)
                if x!=y:changes.append([k,no,i,2*len(edited)+1,sha(x.encode()),sha(y.encode())])
                baseline.append(x);edited.append(y);part.append(y)
            check_quotes(part)
            store[f'分章/{no:03}.txt']=pack(part)+(b'\n' if no<len(seq)else b'')
            if historical:
                d=[v.strip()for v in historical[o:e+1]if v.strip()]
                q=[v for i in range(l,r+1)if not 843<=i<=861 and (v:=clean(t[i]))]
                assert d==q,(k,no,len(d),len(q))
        assert max(Counter(norm(s)for s in edited if len(norm(s))>=20).values())==1
        store['00 存本.txt']=pack(baseline)
        store['02 整理正文.txt']=pack(edited)
        assert b''.join(store[f'分章/{no:03}.txt']for no in range(1,len(seq)+1))==store['02 整理正文.txt']
        store['原件/旧页.txt']=raw([trim(i,t[i])for i in range(seq[0][0],seq[-1][1]+1)])
        if k=='2278-02':
            for j,i in enumerate((179,277),1):store[f'附录/{j:03}.txt']=pack([clean(t[i])])
        if k=='2278-06-02':
            store['对照/引唱定位.csv']=raw(['旧页行,起位,止位,原片段SHA256']+[','.join(map(str,row))for row in positions])
        files[k]=store
    return files,changes,positions
def verify(book,pub,private=None,result=None):
    def rows(f):return list(csv.DictReader(io.StringIO(git(pub,PR,f).decode('utf-8-sig'))))
    prod={r['编号']:r for r in rows('production/list.csv')}
    cat={r['编号']:r for r in rows('sources/cloud/catalog.csv')}
    assert not set(info)&(cat.keys()|prod.keys())
    assert '第一篇'in prod['2278']['底稿范围']and prod['2278']['可开始制作']=='是'
    assert cat['2278']['存本SHA256']=='57fce9c1006d6502a66ef11c9fee3ea4dc418eaf2d8ebf1f7b93e1e9eb4c1836'
    first=git(pub,'adbc76d107bd99062c095ca3a38c1b2ce1a473f5','sources/cloud/text/2278/manuscript.txt')
    assert sha(first)==cat['2278']['存本SHA256']and size(first)==2779
    r=next(r for r in rows('sources/cloud/release-033.csv')if r['编号']=='2278')
    assert r['选本SHA256']==sha(first) and r['公开范围']=='仅公开书目' and r['依据分类']=='旧页待核'
    h=None
    if private:
        b=next((private/'library').glob('*总集/历史底稿/22xx/2278 *.txt')).read_bytes()
        assert sha(b)=='e542de735a692300e040256f338f8adbbd4dc02b95842b286b87fb9992d8c637'
        h=['']+b.decode('utf-8-sig').splitlines()
        b=next((private/'library').glob('*续校/仅可分卷或选篇/2278 */02*.txt')).read_bytes()
        assert sha(b)=='7b2729dd3a0ba27a509a1efec335d9fd29d697724739d1885ed56af6f20ea920'
        rx=re.compile('大会之前开小会|小会之后小小会|穿越不怕死|不是麻将|临高启明同人系列|纪事本末|战斗总结|书友090822170836354|美妙生活中的不妙片段')
        for tab in ('全书总表','八部制作清单','八部备份核验','公开稿件','底稿对照','逐集视频'):
            records=list(csv.DictReader(io.StringIO((private/f'records/audio/{tab}.csv').read_text(encoding='utf-8-sig'))))
            assert not any(rx.search(str(r))for r in records),tab
    files,changes,positions=selection(book,h)
    assert [sha(d['02 整理正文.txt'])for d in files.values()]==[
        '23f3695a22597623c78a5bbdc2388c77700094efe5e74cf2f47a4e5e67a387de',
        '51532550003b220f41d85f7ad8a4b5704309ae6bdce4f93fa9532ac4e11a9613',
        'a704739c87490bc6bc9b0eda1c0d6ee07076b5a2f259daf02115894b6ae9ff48']
    original=git(book,'d0792c9149e555cbb346868e5d5db5d8b63b2bad','content/0002/0035.md').decode().split('---',2)[-1]
    q=norm(files['2278-02']['02 整理正文.txt'].decode())
    matches=difflib.SequenceMatcher(None,q,norm(original),autojunk=False).get_matching_blocks()
    assert [(m.a,m.b,m.size)for m in matches if m.size>=15]==[(4604,2551,115),(4719,2667,56)]
    assert len(changes)==14 and len(positions)==9
    for k,store in files.items():
        if result:
            for name,b in store.items():assert (result/k/name).read_bytes()==b,(k,name)
        b=store['02 整理正文.txt'];print(k,len(info[k]),size(b),sha(b))
    print('引号与标点变动',len(changes),'行，另核对引唱及承接处定位',len(positions),'项。')
    return changes
if __name__=='__main__':
    if not __debug__:raise SystemExit('请启用断言')
    verify(*map(Path,sys.argv[1:]))
