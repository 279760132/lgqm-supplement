"""只读核对S0358题署、引文和重复应答。依次传私存和补遗根目录。"""
from pathlib import Path
from collections import defaultdict
import re,csv,hashlib,sys
if not __debug__:raise SystemExit('请启用断言')
def sh(t):return hashlib.sha256(t if isinstance(t,bytes) else t.encode()).hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def check(v,p):
    d=v/'cloud/081/S0358'
    b=(d/'02 整理正文.txt').read_bytes()
    assert sh(b)=='2db0e521d2ad82c326d234c188cb52480982ea507dc46cbb4a7b02dc8348b906'
    a=['']+b.decode().splitlines()
    cat={int(r['顺序']):r for r in rows(d/'目录.csv')}
    meta={int(r['顺序']):r for r in rows(p/'sources/forum-chapters.csv')if r['编号']=='S0358'and r['分区']=='正文'}
    out=[['编号','原分件','节题','发文号','选本引文起行','题署止行','后续叙事起行','分件引文起行','分件题署止行','分件对照SHA256','选本对照SHA256','选本引文不含题署SHA256','题署行SHA256','原件至选本差异','固定链接']]
    matched=[['编号','组','次数','定位','选本行','原分件','分件行','行SHA256','判定','固定链接']]
    def block(lines,i,j):return sh('\n'.join(lines[i:j+1])+'\n')
    original={}
    for n in [6,8,*range(13,35)]:
        rec=meta[n]
        f,=v.glob(f'library/*/分书/S0358 */分件/{n:03} *.txt')
        data=f.read_bytes()
        assert sh(data)==rec['校读分件 SHA-256']
        original[n]=['']+data.decode().splitlines()
        assert cat[n]['来源']==rec['阅读地址']
    headings=defaultdict(list)
    for n in range(13,35):
        r=cat[n];i=int(r['起行']);z=original[n]
        sig=[u for u in range(i,i+26)if a[u].startswith('—') and '《'in a[u]]
        if n in (31,33):
            assert not sig
            continue
        j,=sig
        assert a[i]==z[1] and a[j]==z[j-i+1] and a[j+2]==z[j-i+3]
        assert not a[i+1]and not a[j+1]and a[j+2]
        diff=[]
        for u in range(i+2,j+1):
            line=z[u-i+1]
            assert len(a[u])==len(line)
            diff.extend((u,pos,old,new)for pos,(old,new)in enumerate(zip(line,a[u]),1)if old!=new)
        assert diff=={14:[(729,84,'“','”')],32:[(2449,281,'“','”')]}.get(n,[])
        headings[a[j]].append((j,block(a,i+2,j-2)))
        out.append(['S0358',n,r['分件名'],meta[n]['章节号或发文号'],i+2,j,j+2,3,j-i+1,block(z,3,j-i+1),block(a,i+2,j),block(a,i+2,j-2),sh(a[j]),'、'.join(f'{u}行{pos}位开引校闭引'for u,pos,prev,now in diff)or'逐字同',r['来源']])
    assert len(out)==21
    groups=[g for g in headings.values()if len(g)>1]
    assert [[x for x,_ in g]for g in groups]==[[683,825],[997,1067,1371],[1141,1273],[1753,1933]]
    assert all(len(set(h for _,h in g))==len(g)for g in groups)
    assert a[879][42:44]=='XX'and a[879][62:69]=='XX-XXXX'and '圣历'in a[879]and '编号为'in a[879]
    assert a[729][103:105]=='**'
    seen=defaultdict(list)
    for i,line in enumerate(a):
        if len(line)>=10:seen[line].append(i)
    dup=[ls for ls in seen.values()if len(ls)>1]
    assert dup==[[283,421],[287,425],[683,825],[997,1067,1371],[1141,1273],[1149,1153],[1209,2375],[1313,1317],[1753,1933]]
    assert a[1311]==a[1315]==a[1319] and a[1147]!=a[1151] and all('你听清了吗'in a[i]for i in (1147,1151))
    assert '宿舍'in a[1207] and '行动吧'in a[2373]
    for k,ls in enumerate(dup,1):
        for u in ls:
            n,=[n for n,r in cat.items()if int(r['起行'])<=u<=int(r['止行'])]
            x=u-int(cat[n]['起行'])+1
            assert original[n][x]==a[u]
            where,note=('文书','前后两处保留，沿用旧校记') if k<=2 else ('题署','题署同，引文内容不同')
            if k in (6,7,8):
                where='应答'
                note={6:'两次告知各需答复',7:'前往宿舍与执行行动两种场合',8:'三次回应间两次要求提高音量'}[k]
            matched.append(['S0358',k,len(ls),where,u,n,x,sh(a[u]),note,cat[n]['来源']])
    return {'insets':out,'repeated-lines':matched}
if __name__=='__main__':
    for name,data in check(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-174.csv').open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in data]
        print(name,len(data)-1)
