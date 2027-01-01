"""核对旧书库标记、历史存本、分件差异与连载断点。三参数依次为公库、私存、只读原书库。"""
import csv, hashlib, re, subprocess, sys
from pathlib import Path
rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def sha(x):
    return hashlib.sha256(x).hexdigest()
def verify(p,v,o):
    with (p/'catalog.csv').open(encoding='utf-8-sig') as f:
        cat={r['卷号']:r for r in csv.DictReader(f) if r['卷号'] in ('2147','2202')}
    rows=[['编号','书名','署名','原页行','历史存本行','续校正文行','核对项','末次更新据旧页','旧页行SHA256','历史存本SHA256','续校正文SHA256','来源']]
    for k in ['2147','2202']:
        r=cat[k]
        z=subprocess.check_output(['git','-C',str(o),'show',rev+':data/wikitext/'+r['作品']+'.txt'])
        assert sha(z)==r['原底稿SHA256']
        wiki=['']+z.decode().splitlines()
        a,=v.glob('library/*/历史底稿/*/'+k+' *txt')
        b,=v.glob('library/*续校/核对/567组原存/'+k+'.txt')
        d,=v.glob('library/*续校/未完或缺文/'+k+' */02 正文.txt')
        h=['']+a.read_text().splitlines()
        m=['']+b.read_text().splitlines()
        body=['']+d.read_text().splitlines()
        dt='2017-03-11' if k=='2147' else '2014-10-30'
        assert any('最近更新' in x and dt in x for x in wiki)
        def add(i,t,j=0,l=0):
            rows.append([k,r['作品'],r['作者'],str(i),str(j or ''),str(l or ''),t,dt,sha(wiki[i].encode()),sha(a.read_bytes()),sha(d.read_bytes()),r['阅读地址']+'#L'+str(i)])
        n=26 if k=='2147' else 19
        assert '未完结' in wiki[n] and '完结情况' in wiki[n]
        add(n,'旧页明标未完结')
        if k=='2147':
            assert '4933651916' in wiki[11]
            add(11,'贴吧原帖4933651916')
            assert h[143].strip()=='〔图注  〕' and h[142]==''
            assert m==h[:142]+h[144:]
            assert len(body)==510 and body==[s.replace('圌','') for s in m]
            assert sum(x.count('圌')for x in m)==18
            for i,j,l in [(116,77,77),(190,143,0),(229,181,179)]:
                assert wiki[i].startswith('[[Image:') and h[j].startswith('〔图注')
                if l:
                    assert body[l]==h[j] and h[j][4:-1] in wiki[i]
                add(i,'题注保留，未验图' if l else '历史空图注，续校未收入；前后段连续',j,l)
            for i,l,t in [(188,141,'空图注前段'),(193,143,'空图注后段'),(580,507,'求救'),(582,509,'存本止于冲突中')]:
                j=l if l<=141 else l+2
                assert wiki[i]==body[l]==h[j]
                add(i,t,j,l)
        else:
            assert '4013254' in wiki[7]
            add(7,'旧署北朝原帖4013254')
            assert h[82]=='' and h[83]==wiki[110]=='—'*32
            assert m==h[:82]+h[84:]
            assert len(body)==552 and body==[s.replace('囗','口') if i in [11,13]else s for i,s in enumerate(m)]
            add(110,'一、二章之间只去横线和空行',83)
            for idx,(i,l)in enumerate([(28,1),(112,83),(195,165),(274,243),(379,347),(522,489)]):
                j=l+2 if idx else l
                assert wiki[i].strip('= ')==body[l]==h[j]=='第'+'一二三四五六'[idx]+'章'
                add(i,body[l],j,l)
            assert '道然兄' in wiki[70] and wiki[72].startswith('（**') and '私下给取了一个道然' in wiki[72]
            for i,j,l,t in [(70,43,43,'称字号处'),(72,45,45,'双星位于括注开头，作者解释自拟字号'),(584,553,551,'第六章止于辩论备稿进展')]:
                assert wiki[i]==body[l]==h[j]
                add(i,t,j,l)
    return rows

if __name__=='__main__':
    rows=verify(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('serial-180.csv').open(encoding='utf-8-sig') as h:
        assert rows==list(csv.reader(h))
    print('2147 / 2202 OK',len(rows)-1)
