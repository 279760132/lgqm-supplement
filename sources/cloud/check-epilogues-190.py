"""参数依次为私存、补遗根目录，可选第三项为S0049-39选本目录。"""
import csv,json,io,hashlib,re,sys,unicodedata,subprocess
from pathlib import Path
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
BASE='47c09022676e7806eb50974b8bd48b05e3428e56'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
K='S0049-39'
D='85414ca112ecddc23b2f6ac3f815828c098c104f8672e7780e923e21a1afb226'
def h(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def count(b):return len(''.join(b.decode().split()))
def git(p,r,f):return subprocess.check_output(['git','-C',str(p),'show',r+':'+f])
def csvdata(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(p):return csvdata(p.read_bytes())
def one(d,g):
    item,=d.glob(g)
    return item
def verify(v,p,d=None):
    if d is None:d=v/'cloud/190'/K
    def rows(file):return [q for q in csvdata(git(p,BASE,file))if q['编号']=='S0049']
    cat,=rows('sources/cloud/catalog.csv')
    jobs={r['编号']:r for r in csvdata(git(p,BASE,'production/list.csv'))}
    assert jobs['S0049']['已生成音频']=='未见' and K not in jobs
    m=v/'cloud/013/S0049'
    b=(m/'02 整理正文.txt').read_bytes()
    assert h(b)==cat['存本SHA256']
    a=['']+b.decode().splitlines()
    assert '**'in a[2527]
    ch=rows('sources/cloud/chapters-013.csv')
    toc=rows('sources/cloud/toc-013.csv')
    old=[r for r in rows('sources/collection-5-parts.csv') if r['分区']=='正文']
    assert len(ch)==len(old)==len(toc)==41
    sel=read(d/'目录.csv')
    assert len(sel)==3
    table=[['母号','原顺序','目录行','目录题名','原楼','发文号','原题','日期','母稿起行','母稿止行','范围','选本起行','选本止行','原件指纹','来源']]
    text=b'';tokens=[];allb=[]
    for i,(c,t,r)in enumerate(zip(ch,toc,old),1):
        assert c['顺序']==r['顺序']==t['顺序']==str(i)
        assert c['发文号或分区']==t['发文号']==r['发文号'] and r['署名']=='chensf'
        n=(m/f'分章/{i:03}.txt').read_bytes()
        assert h(n)==c['整理SHA256']
        start=end=''
        if i>=39:
            j=i-38
            raw=one(v,f'library/*/分书/S0049 */分件/{i:03} *.txt').read_bytes()
            assert c['原分件SHA256']==r['分件 SHA-256']==h(raw)
            assert raw==n==(d/f'分章/{j:03}.txt').read_bytes()
            assert raw.decode().splitlines()==a[int(c['起行']):int(c['止行'])+1]
            assert r['分件名']==c['题名']==t['存件题名'] and t['目录题名'].startswith('《尾声'+str(j))
            assert r['阅读地址']==c['来源']==t['来源']
            q=raw.decode()
            assert not re.search(r'[*□×�]|[Xx]{2,}|[\u200b\u200c\u200d]|唱|插图|见图|附图|歌词|图片',q)
            for u in q.splitlines():
                assert all(u.count(x)==u.count(y) for x,y in ('“”','‘’','（）','《》'))
            start=len(text.splitlines())+1;text+=raw;end=len(text.splitlines())
            w=sel[j-1]
            assert list(w.values())==[K,str(j),c['题名'],str(start),str(end),str(count(raw)),h(raw),c['来源']]
            tokens.append(norm(q));allb.append(h(raw))
        table.append(['S0049',i,t['目录行'],t['目录题名'],r['楼层'],r['发文号'],r['分件名'],r['日期'],c['起行'],c['止行'],K if i>=39 else '母号待核',start,end,r['分件 SHA-256'],r['阅读地址']])
    assert h(text)==D and count(text)==17977 and text==(d/'00 存本.txt').read_bytes()==(d/'02 整理正文.txt').read_bytes()
    assert '浴室话租界'in toc[39]['目录题名'] and '澡堂话租界'in a[3501] and '全文完'in a[3765]
    assert '魏藻德'in a[3407] and '三人'in a[3499] and '张明远'in a[3517] and '陈子龙'in a[3759]
    assert '全文完'in toc[40]['目录题名'] and '尾声'not in toc[37]['目录题名']
    root=one(v,'*/*/底稿对照.csv').parent
    tables={p.name:read(p)for p in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(v,'*/*复核/成品排重.csv'))
    tables['旧排除']=read(one(v,'*/*十四辑/已制核查.csv'))
    tables['制作候选与排除']=[r for r in read(one(v,'*/*复核/制作候选与排除.csv')) if r['安排']in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    keys='扬子江战役 chensf 532648929 532648953 532648987 澡堂话租界 浴室话租界 尾声股票 尾声是非 张明远 李德厚'.split()
    keys.extend(x[:12]for x in [*allb,D])
    def hit(r):
        s=norm(' '.join(str(y) for y in r.values()))
        return any(k in s for k in keys)
    for name,rs in tables.items():assert not any(hit(r)for r in rs),name
    assert {k for k,r in jobs.items()if hit(r)}=={'S0049'}
    grams={t[i:i+15]for t in tokens for i in range(len(t)-14)}
    idx=one(v,'*/*总集/底稿索引.csv')
    n=0;hits=[]
    for r in read(idx):
        f=idx.parent/r['文件']
        if not f.is_file():continue
        b=f.read_bytes()
        assert h(b)==r['SHA256']
        z=norm(b.decode('utf-8-sig'))
        if any(z[i:i+15] in grams for i in range(len(z)-14)):hits.append((r['卷号'],r['原序']))
        n+=1
    assert n==3523 and not hits,hits
    print('历史项目表',len(tables),'总集',n,'命中',hits)
    return {'epilogues':table}
if __name__=='__main__':
    for name,table in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-190.csv').open(encoding='utf-8-sig',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in table]
