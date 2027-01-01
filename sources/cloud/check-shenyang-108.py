"""2795。依次给私存库及原始书库的本地 Git 根目录。可选第三参数为108私稿目录。"""
import csv,hashlib,re,subprocess,sys
from pathlib import Path
from urllib.parse import quote

REF='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NAME='诸神之战——八大锤会战盛京城 贼酋洪太束手就擒'
BASE='https://github.com/lzjluzijie/lgqm/blob/'+REF+'/data/wikitext/'+quote(NAME)+'.txt#L'
SRC='e5efe58250902addccdce047a910bafe199a0a2397efc415b8257315fb4f9dc3'
def h(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(re.sub(r'\s','',b.decode()))
def unq(s):return re.sub('[“”]','',s)

def build(pri,wiki):
    loc=Path(pri)/'cloud/086/2795'
    raw=(loc/'02 整理正文.txt').read_bytes()
    assert h(raw)==SRC
    first=[r for r in csv.DictReader((loc/'目录.csv').open(encoding='utf-8-sig'))]
    oldchap=[(loc/'分章'/f'{n:03}.txt').read_bytes() for n in range(1,7)]
    assert len(first)==len(oldchap)==6 and b''.join(oldchap)==raw
    for r,c in zip(first,oldchap):assert h(c)==r['校后分件SHA256']
    origin=subprocess.check_output(['git','-C',str(wiki),'show',REF+':data/wikitext/'+NAME+'.txt'])
    assert h(origin)=='3d17698f0bf4337935a3183f917ac08786f35700ff6f485b0d3ae0cbfb1c4159'
    w=['']+origin.decode().splitlines()
    s=['']+raw.decode().splitlines()
    assert len(s)==1064
    assert [j for j,t in enumerate(w)if '纠错' in t]==[455,477]
    assert [i for i,t in enumerate(s)if '纠错' in t]==[399,421]
    refs={11:50,119:174,165:220,173:228,181:236,219:274,303:358,387:443,399:455,407:463,413:469,421:477,423:479}
    for i,j in refs.items():assert unq(s[i])==unq(w[j]),(i,j)
    assert '盛京（沈阳）' in s[11] and '沈阳，即现在的盛京' in s[421]
    assert '西支队' in s[11] and '西支队' in s[303]
    assert re.search('120里.*离沈阳20里.*废弃农庄.*军情局.*装备',s[119])
    assert re.search('盛京城外20里.*果树.*军情局.*埋藏',s[303])
    assert re.search('昨夜.*军情局.*果园.*盔甲.*王纲堡',s[387])
    assert [i for i,t in enumerate(s[:399]) if re.search('(?<![0-9])20里',t)]==[119,165,303]
    assert '大辽河'in s[165]
    assert '20公里外的沈阳城'in s[399] and '20公里错打成20里'in s[399]
    assert '耀州西墙'in s[173] and '西侧城墙'in s[181]
    assert '盛京'in s[413] and '浑河桥'in s[413]
    assert [i for i,t in enumerate(s[385:421],385) if re.search('西(侧城)?墙',t)]==[413]
    assert '城外七里' in s[407] and '南墙'in s[421] and '不到1公里'in s[421] and '南墙'in s[423]
    notes=[('到沈阳的距离',s[399][42:69]),('浑河桥与城墙',s[421][111:125])]
    assert notes[0][1].startswith('（纠错') and notes[0][1].endswith('）。')
    assert notes[1][1]=='（纠错，上文写成西墙，改回）'
    edits=[
        (119,42,'20里','20公里',455,'按注定位，军情局埋装计划。120里日程照存'),
        (303,9,'20里','20公里',455,'按注定位，盛京城外交接装备，与119、387相应'),
        (399,43,notes[0][1],'',455,'原注及后句号另存，前句已用句号'),
        (413,123,'西侧城墙','南侧城墙',477,'按注定位，浑河桥前后仅此一处，423复见南墙'),
        (421,112,notes[1][1],'',477,'原注另存，保留桥距与墙向')]
    out=s[:]
    rows=['编号 086行 原页行 首位 末位 原文 校后 依据原页行 依据 原行SHA256 校后行SHA256 旧页 依据页'.split()]
    for i,pos,a,b,ref,why in edits:
        j=refs[i]
        end=pos-1+len(a)
        assert s[i][pos-1:end]==w[j][pos-1:end]==a
        out[i]=s[i][:pos-1]+b+s[i][end:]
        assert out[i][:pos-1]+a+out[i][pos-1+len(b):]==s[i]
        rows.append(list(map(str,['2795',i,j,pos,end,a,b,ref,why,h(s[i].encode()),h(out[i].encode()),BASE+str(j),BASE+str(ref)])))
    assert out[219]==s[219] and out[219].count('**')==2
    assert out[119][31:35]=='120里' and out[165]==s[165] and out[173]==s[173] and out[181]==s[181]
    full=('\n'.join(out[1:])+'\n').encode()
    chapters=[]
    for r in first:
        lo,hi=int(r['校后起行']),int(r['校后止行'])
        b=('\n'.join(out[lo:hi+1])+'\n').encode()
        chapters.append((r['分件名'],b))
    assert b''.join(c for _,c in chapters)==full
    assert [i for i,c in enumerate(oldchap,1) if c!=chapters[i-1][1]]==[1,2,3]
    annex=[(title,(note+'\n').encode())for title,note in notes]
    assert size(raw)+2==size(full)+sum(size(b)for _,b in annex)
    return full,chapters,annex,rows

if __name__=='__main__':
    full,ch,ann,edits=build(*sys.argv[1:3])
    file=Path(__file__).with_name('shenyang-108.csv')
    assert list(csv.reader(file.open(encoding='utf-8-sig')))==edits
    if len(sys.argv)>3:
        base=Path(sys.argv[3])
        assert (base/'02 整理正文.txt').read_bytes()==full
        for sub,parts in [('分章',ch),('附录',ann)]:
            for i,(_,data) in enumerate(parts,1):
                assert (base/sub/f'{i:03}.txt').read_bytes()==data
    print('2795',size(full),h(full),len(ch),len(ann),sum(size(x) for _,x in ann))
