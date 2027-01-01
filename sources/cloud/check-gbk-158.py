"""核验2314六处候选的字节往返。仅在内存操作，不对其他作品做替换。"""
import csv,hashlib,io,json,re,subprocess,sys
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
PUB='e934098f177141057ec58b0ab20cedfe9bacd2b3'
ORG='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
HTML='a3c19d7ae4d83fcb2d667d9fc54444cb680c5ffe57b3a4845681b9ad3b7f4e9f'
SPACE='　'.encode('gbk')
assert SPACE==b'\xa1\xa1'
def sha(x):return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()
def git(p,h,f):return subprocess.check_output(['git','-C',p,'show',h+':'+f])
def replay(raw,edited):
    assert sha(raw)=='32d2ec9063e01c038d15989bf8d538902a55aec6bfaa2da797990466967fa322'
    assert sha(edited)=='074a0b88f9be790f363eccf1650f976b3c8053d944dad51bb32959f3a7903020'
    t=raw.decode()
    assert len(t.splitlines())==51 and t.count('１')==t.count('埃。')==3 and t.count('。。')==7
    assert t.replace('１','１”').encode()==edited
    trial=t.replace('１','！”').replace('埃。','啊。。')
    assert trial.count('。。')==10 and trial.count('****')==1
    assert all(row.count('“')==row.count('”')for row in trial.splitlines())
    b=trial.encode('gbk')
    assert '　'not in trial and b.count(SPACE)==6 and all(m.start()%2==1 for m in re.finditer(SPACE,b))
    assert b.replace(SPACE,b'').decode('gbk').encode()==raw
    assert trial.replace('！”','１”').replace('啊。。','埃。').encode()==edited
    return trial
def verify(p,v,o,snapshot=None):
    def rd(name):
        b=git(p,PUB,'sources/cloud/'+name+'.csv')
        return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
    book={r['编号']:r for r in rd('catalog')}
    queue=[r['编号']for r in rd('queue-151')if r['151批末']=='待核']
    assert len(queue)==56 and '2314'in queue
    d=v/'cloud/026/2314'
    page=git(o,ORG,'data/wikitext/女临时工的最终下落.txt')
    assert page==(d/'对照/旧页.txt').read_bytes()
    old=['']+page.decode().splitlines()
    witness,=[a for a in json.loads((v/'cloud/121/wayback-121.json').read_text())if a['编号']=='2314']
    assert witness['页面SHA256']==HTML and str(witness['修订'])=='5720'
    if snapshot:
        from lxml import html
        b=snapshot.read_bytes()
        assert sha(b)==HTML
        remote=['']+html.fromstring(b.decode()).get_element_by_id('mw-content-text').text_content().splitlines()
    raw=(d/'00 存本.txt').read_bytes()
    edited=(d/'02 整理正文.txt').read_bytes()
    trial=replay(raw,edited)
    def lines(b):return ['']+b.decode().splitlines()
    a,c,y=lines(raw),lines(edited),['']+trial.splitlines()
    table=[['编号','旧库行','修订5720净行','026行','原列','旧库符号','026读本符号','候选读法','候选GBK','模拟误删后GBK','原行SHA256','026行SHA256','试校行SHA256']]
    for n in range(1,52,2):
        i=n+25+2*(n>47)
        j=40+n//2+(n>47)
        assert a[n]==old[i].strip()
        if snapshot:assert a[n]==remote[j].strip()
        if n==31:assert a[n]==witness['疑点行']['55']==c[n]==y[n]and a[n][20:24]=='****'
        if n not in (3,9,11,19,21,27):
            assert a[n]==c[n]==y[n]
            continue
        source,sel,fix=('１','１”','！”')if n<=11 else('埃。','埃。','啊。。')
        pos=a[n].index(source)
        assert a[n].replace(source,sel)==c[n] and a[n].replace(source,fix)==y[n]
        e=fix.encode('gbk')
        assert e.replace(SPACE,b'')==source.encode('gbk')
        table.append(['2314',i,j,n,pos+1,source,sel,fix,e.hex().upper(),source.encode('gbk').hex().upper(),sha(a[n]),sha(c[n]),sha(y[n])])
    hashes=[['编号','范围','非空白字符','UTF8字节','SHA256']]
    for name,data in [('026原存本',raw),('026补闭引',edited),('158六处试校',trial.encode()),('158模拟字节误删',trial.encode('gbk').replace(SPACE,b'').decode('gbk').encode())]:
        hashes.append(['2314',name,len(''.join(data.decode().split())),len(data),sha(data)])
    assert hashes[1][2:]==hashes[-1][2:]
    inv={x[1]:v/'library'/f for f,x in json.loads((v/'inventory/library.json').read_text()).items()if f.endswith('.txt')and x[2]=='plain'}
    against=[['编号','行','列','词形','判断','行SHA256']]
    for k in queue:
        h=book[k]['存本SHA256']
        if k=='S0261':
            parts=[]
            for r in rd('segments-085'):
                if r['编号']!=k:continue
                t=r['校后分件SHA256']
                b=inv.get(t,v/'cloud/085/S0261/007 校后.txt').read_bytes()
                assert sha(b)==t
                parts.append(b)
            assert len(parts)==18
            b=b'\n'.join(parts)
        elif h in inv:b=inv[h].read_bytes()
        else:b=next(x.read_bytes()for x in (v/'cloud').glob('*/'+k+'/*.txt')if sha(x.read_bytes())==h)
        assert sha(b)==h
        for n,z in enumerate(b.decode().splitlines(),1):
            for m in re.finditer('１(?![０-９])|埃。',z):
                if k=='2314':obj='仅作试校'
                else:
                    assert m.group()=='埃。' and m.start()>0 and z[m.start()-1]=='尘'
                    obj='尘埃一词，保留'
                against.append([k,n,m.start()+1,m.group(),obj,sha(z)])
    assert len(against)==10
    return {'gbk-edits':table,'gbk-trials':hashes,'gbk-controls':against}
if __name__=='__main__':
    if len(sys.argv)not in (4,5):raise SystemExit('公开库 私存根 原始书库 [修订5720的HTML]')
    for name,tab in verify(*map(Path,sys.argv[1:])).items():
        f=Path(__file__).with_name(name+'-158.csv')
        assert list(csv.reader(f.open(encoding='utf-8-sig')))==[list(map(str,r))for r in tab],name
        print(name,len(tab)-1)
    print('已核修订5720净段'if len(sys.argv)==5 else '已核121批回执和55行，未载入完整HTML')
