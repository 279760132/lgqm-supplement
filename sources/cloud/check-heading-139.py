"""离线核对2395三件与历史快照，另核S0049三篇尾声未拆选。"""
from pathlib import Path
import argparse,subprocess,re,csv,io,hashlib,json
if not __debug__:
    raise SystemExit('请启用断言')
WK='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PR='3159427d24108d00b60cd2b9bc60a60b7dd05314'
PAGE='4b703f7a05213118ada38051de742cbb3e568db04f9efd702cf51ad744c869db'
ROOT=Path(__file__).parent
def sha(s):return hashlib.sha256(s if isinstance(s,bytes)else s.encode()).hexdigest()
def git(p,c,f):return subprocess.check_output(['git','-C',str(p),'show',c+':'+f])
def refs(p,f,k):return [r for r in csv.DictReader(io.StringIO(git(p,PR,f).decode('utf-8-sig')))if r['编号']==k]
def data(book,pub):
    t=['']+git(book,WK,'data/wikitext/张计谋选集.txt').decode().splitlines()
    assert t[55]=='==《澳宋四百年》=='and t[177]=='==《过明论》=='
    pri=refs(pub,'sources/cloud/wayback-121.csv','2395')
    assert [(int(r['旧页行']),int(r['快照行']),int(r['快照位']))for r in pri]==[(99,65,52),(101,66,22)]
    assert all(r['页面SHA256']==PAGE and sha(t[int(r['旧页行'])])==r['旧行SHA256']for r in pri)
    pieces=refs(pub,'sources/cloud/ranges-039.csv','2395')
    mapping={'01':[(40+2*i,31+i)for i in range(5)],
             '02':[(55,42)]+[(i,44+(i-57)//2)for i in range(57,172,2)if i not in (81,103,123,131)],
             '09':[(177,107),(181,111),(184,113),(187,116)]+[(i,118+(i-189)//2)for i in range(189,232,2)]}
    names={'01':'卷首','02':'《澳宋四百年》','09':'《过明论》'}
    rows=[];packed={}
    for item in pieces:
        key=item['版本'];ls=[]
        for j,(i,z)in enumerate(mapping[key]):
            val=t[i].strip().strip('=').strip().replace("'''","")
            assert val
            if '**'in val:
                assert key=='02' and (i,z)in [(99,65),(101,66)]
            ls.append(val)
            rows.append(['2395',key,names[key],2*j+1,i,z,len(val),val.index('**')+1 if '**'in val else '',sha(t[i]),sha(val),item['来源']+'#L'+str(i),pri[0]['历史地址']])
        packed[key]=('\n\n'.join(ls)+'\n').encode()
        assert sha(packed[key])==item['SHA256'],(key,sha(packed[key]))
    assert len(rows)==86 and [r[3]for r in rows if r[7]]==[43,45]
    return rows,packed

def page(b,rows):
    from lxml import html
    z=html.fromstring(b.decode()).get_element_by_id('mw-content-text')
    root=(z.xpath('.//*[@class="mw-parser-output"]')or[z])[0]
    text=['']+root.text_content().splitlines()
    assert '未完结'in text[10]
    assert re.search('"wgRevisionId":(\\d+)',b.decode())[1]=='15761'
    assert [a.text_content()for a in root.xpath('.//h2')][-2:]==['《澳宋四百年》','《过明论》']
    star=[(i,el.xpath('preceding::h2[1]')[0].text_content()) for i,el in enumerate(root.xpath('.//p'),1)if '**'in el.text_content()]
    assert star==[(29,'《澳宋四百年》'),(30,'《澳宋四百年》')]
    assert all(sha(text[r[5]].strip())==r[9]for r in rows)
    return dict(页面SHA256=sha(b),双星节点=star,渲染行={str(r[5]):sha(text[r[5]].strip())for r in rows})

def epilogues(pub,pri):
    old=refs(pub,'sources/cloud/chapters-013.csv','S0049')
    toc=refs(pub,'sources/cloud/toc-013.csv','S0049')
    volume=pri/'cloud/013/S0049'
    t=(volume/'02 整理正文.txt').read_text().splitlines()
    assert t[2526][135:137]=='**'
    origin,=(pri/'library').glob('*/分书/S0049 *')
    result=[]
    for n in [39,40,41]:
        chapter=old[n-1]
        link=chapter['来源']
        bare=(volume/'分章'/f'{n:03}.txt').read_bytes()
        source,=(origin/'分件').glob(f'{n:03} *.txt')
        a,b=map(int,(chapter['起行'],chapter['止行']))
        assert bare==source.read_bytes()==('\n'.join(t[a-1:b])+'\n').encode()
        assert sha(bare)==chapter['原分件SHA256']==chapter['整理SHA256']
        text=bare.decode()
        assert '*'not in text and text.count('“')==text.count('”') and text.count('‘')==text.count('’')
        result.append(['S0049',n,83+(n-39)*2,toc[n-1]['目录题名'],chapter['题名'],a,b,chapter['发文号或分区'],len([s for s in text.splitlines()if s]),len(''.join(text.split())),sha(bare),link])
    assert sum(r[9]for r in result)==17977
    return result

def check(a):
    rows,packed=data(a.original,a.public)
    def compare(name,records):
        with (ROOT/name).open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))[1:]==[list(map(str,r))for r in records]
    compare('heading-139.csv',rows)
    if a.private:
        root,=(a.private/'library').glob('*续校/仅可分卷或选篇/2395 *')
        for k,blob in packed.items():
            part,=root.glob(k+' *.txt')
            assert blob==part.read_bytes()
        snap,=[r for r in json.loads((a.private/'cloud/121/wayback-121.json').read_text())if r['编号']=='2395']
        assert snap['页面SHA256']==PAGE
        assert all(sha(snap['疑点行'][str(r[5])])==r[9]for r in rows if r[7])
        compare('epilogues-139.csv',epilogues(a.public,a.private))
        print('三件与原档一致，S0049尾声三篇仍在母本。')
    if a.evidence:
        obj=json.loads(a.evidence.read_text())
        assert obj['页面SHA256']==PAGE and obj['双星节点']==[[29,'《澳宋四百年》'],[30,'《澳宋四百年》']]
        assert obj['渲染行']=={str(r[5]):r[9]for r in rows}
    if a.html:
        assert page(a.html.read_bytes(),rows)['页面SHA256']==PAGE
    print('2395共86行，两处双星都在《澳宋四百年》。')

if __name__=='__main__':
    pa=argparse.ArgumentParser(description=__doc__)
    pa.add_argument('original',type=Path)
    pa.add_argument('public',type=Path)
    pa.add_argument('private',nargs='?',type=Path)
    pa.add_argument('--html',type=Path)
    pa.add_argument('--evidence',type=Path)
    check(pa.parse_args())
