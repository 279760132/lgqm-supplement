"""2381，只读核对。原书库、私存库根目录作为两个参数。仅报段位和摘要。"""
from hashlib import sha256
from pathlib import Path
import subprocess,sys

W = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
BODY = 'c5f39d3e82e9a87b4b414dc1f1602911e61c948d25e0ac84cfc71eae488756db'
NOTES = '22efce512dafe0b6daf4841e1ebbc2d61ffb5bc23abe5d3a7273d933ce5024b2'
TRIAL = '07351b5259e6a780932090074f1b0d4540195fde6f8d664a557ae8d67159cea8'
GAPS = ((437,439,363,365),(787,813,683,685),(1274,1288,1119,1121))
EDIT = ((81,20,25),(335,23,36),(335,40,52),(335,56,94),(439,132,140))

def verify(original,private):
    w=subprocess.check_output(['git','-C',original,'show',W+':data/wikitext/广西剿匪记.txt']).decode().splitlines()
    assert 'wanf06' in w[9] and '4012044427' in w[10] and w[25].endswith('= 完结')
    home,=Path(private).glob('*/*编校/*/2381 *')
    rules,=[p for p in Path(private).glob("*/*/*/rules5.py") if "save(2381," in p.read_text()]
    assert '三处原已省去的歌段' in rules.read_text().splitlines()[41]
    def lines(prefix,digest,n,count):
        p,=home.glob(prefix+' *txt')
        b=p.read_bytes()
        assert sha256(b).hexdigest()==digest
        a=b.decode().splitlines()
        assert len(a)==n and not any(a[1::2]) and all(a[::2])
        assert sum(len(''.join(t.split())) for t in a)==count
        return a
    a=lines('02',BODY,1123,42841)
    ann=lines('03',NOTES,85,1818)
    gaps={i for lo,hi,*_ in GAPS for i in range(lo,hi+1,2)}
    bmap,nmap={},{}
    i=j=1
    for ln in range(36,1297):
        s=w[ln-1]
        if not s or ln in gaps:
            continue
        if i<=len(a) and a[i-1]==s.strip('='):
            bmap[i]=ln
            i+=2
        else:
            assert j<=len(ann) and ann[j-1]==s.strip('='),ln
            nmap[j]=ln
            j+=2
    assert len(bmap)==562 and len(nmap)==43 and len(gaps)==24
    assert sum(bool(t) for t in w[35:1296])==629
    assert [x for x in bmap.values() if w[x-1].startswith('==')]==[36,64,108,171,221,284,353,421,475,569,633,675,711,751,825,895,947,1005,1096,1228]
    assert [nmap[i] for i in [19,21,23,83,85]]==[277,280,282,1294,1296]
    assert a[-1].endswith('全文完。')
    for lo,hi,l,r in GAPS:
        assert bmap[l]==lo-2 and bmap[r]==hi+2
        print('移出位置',lo,hi,(hi-lo)//2+1,'段，现',l,r,'之间')
    assert [bmap[i] for i in (817,819)]==[959,961]
    assert [bmap[i] for i in (11,23,31,173,693,695,705,707,811,1083)]==[46,58,70,223,827,829,839,841,953,1236]
    assert '朝鲜人' in a[10] and '朝鲜人' in ann[20] and a[22][93:97]=='????'
    assert a[172].startswith('**年') and a[692][16]=='*' and a[694][171:175]=='*月*日' and a[704]=='**年**月**日'
    assert '一位元老的私信' in a[706] and '导师' in a[810] and '导师' in a[1082]
    assert [bmap[i] for i in (81,335,439)]==[122,403,521]
    for ln,start,end in EDIT:
        t=a[ln-1]
        assert t[start-1]=='“' and t[end-1]=='”'
        a[ln-1]=t[:start-1]+'‘'+t[start:end-1]+'’'+t[end:]
    trial=sha256()
    for line in a:
        stack=[]
        for c in line:
            if c in '“‘':
                assert not stack or stack[-1]!=c
                stack.append(c)
            elif c in '”’':
                assert stack.pop()==dict(zip('”’','“‘'))[c]
        assert not stack
        trial.update((line+'\n').encode())
    assert trial.hexdigest()==TRIAL
    print('2381，20章，正文562段，附录43段，另定位24段。五组内引试校',TRIAL)

if __name__=='__main__':
    verify(*sys.argv[1:])
