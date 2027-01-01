"""2625 旧页、图注与受众提示复核。私存根目录 补遗根目录 [--snap 回放文件] [--original 原书库]。"""
import argparse,csv,hashlib,io,re,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
HERE=Path(__file__).resolve().parent
K='2625'
BASE='ad2aca830102345abdbb1ebbcb5e535b1ae1e366'
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
TITLE='田亮率53士兵救杜雯'
def sha(x):return hashlib.sha256(x.encode()if isinstance(x,str)else x).hexdigest()
def get(repo,rev,name):return subprocess.check_output(['git','-C',str(repo),'show',rev+':'+name])
def parse(data):return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
def one(rows):
    r,=rows
    return r
def verify(v,p,snap=None,original=None):
    def old(name):return get(p,BASE,name)
    def rows(name,k=K):return [r for r in parse(old('sources/cloud/'+name+'.csv'))if r['编号']==k]
    selected=one(rows('catalog'))
    jobs={r['编号']:r for r in parse(old('production/list.csv'))}
    assert [selected[x]for x in ('作品','署名','分类')]==[TITLE,'拉克就dsfjl','H']
    assert [jobs[K][x]for x in ('可开始制作','已生成音频','已制成视频','已上传B站')]==['待核','未见','未见','未见']
    assert all(jobs[k]['已生成音频']=='是'for k in ('2319','2499'))
    assert '已向同人作者沟通并取得全部同人文的转载授权'in old('sources/cloud/review-197.md').decode()
    d=v/'cloud/065'/K
    before=(d/'00 存本.txt').read_bytes()
    after=(d/'02 整理正文.txt').read_bytes()
    assert sha(before)=='749b31e9eabf871bd427dc582ee335a9d66d7fa2922d624d1411414ddc0b9a0d'
    assert sha(after)==selected['存本SHA256']=='29576cac1d119ca44dfa0d9925ded7de5575ee03570bb7c00e52228321b4b865'
    assert after==(d/'分章/001.txt').read_bytes() and len(''.join(after.decode().split()))==3673
    assert parse((d/'目录.csv').read_bytes())==rows('chapters-065')
    a=['']+before.decode().splitlines();b=['']+after.decode().splitlines()
    assert len(a)==len(b)==74 and not any(a[2::2]+b[2::2])
    assert [i for i in range(1,74)if a[i]!=b[i]]==[5,47,73]==[int(t['原行'])for t in rows('edits-065')]
    assert a[5].replace('。。。。','……')==b[5]and a[47].replace('。。。。。','……')==b[47]
    assert a[73].endswith('，')and b[73]==a[73][:-1]+'。'
    assert b[61][3]=='“'and b[61][9]=='”'
    assert b[17][-12:-1]==b[19][4:-1] and len(b[19][4:-1])==11 and b[19].startswith('〔图注 ')
    assert b[21].startswith('随着郑三')and b[73][21:28]=='救出田亮和杜雯'and b[73].endswith('升为团长。')
    assert b[47][101:103]=='军官'and b[51][12:14]=='男人'
    assert b[51][19:22]==b[67][4:7]=='傻孩子' and b[55][37:39]=='以后'and b[55][44:46]=='弟弟'
    assert b[71][95:99]=='20分钟'and not re.search('未成年|未满|岁|法定年龄|少年|男童|女童|年龄|年纪|幼儿',after.decode())
    assert all(x.count('“')==x.count('”') for x in b)
    assert not re.search(r'[*□█�]|见图|如图|图中|图示|下图|上图',after.decode())
    assert len(set(b[1::2]))==37
    oldlines=rows('pending-lines-065')
    assert [int(t['存本行'])for t in oldlines]==list(range(1,74,2))
    src={i:a[i]for i in range(1,74,2)}
    src[61]=a[61][:-1]+'"'
    if original:
        page=['']+get(original,WIKI,'data/wikitext/'+TITLE+'.txt').decode().splitlines()
        assert '{{不当内容声明}}'in page[1]and '完结情况 = 完结'in page[26]
        assert TITLE+'.png'in page[4]and TITLE+'.png'in page[52]and b[19][4:-1] in page[52]
        assert '4303307019'in page[14]
        for r in oldlines:assert sha(page[int(r['旧页行'])])==r['旧页行SHA256']
        for k in ['2319','2499']:
            t=jobs[k]['作品']
            assert '{{不当内容声明}}'in get(original,WIKI,'data/wikitext/'+t+'.txt').decode()
    row=one(rows('snapshot-121'))
    assert row['修订号']=='9391' and row['页面SHA256']=='74552684f82aa418b11389aae9a1bd9ba002816487146147d1ed26908145f740'
    loc=list(range(470,479))+[482]+list(range(485,492))+list(range(493,499))+list(range(500,513))+[514]
    if snap:
        from lxml import html
        raw=snap.read_bytes();assert sha(raw)==row['页面SHA256']
        root=one(html.fromstring(raw.decode()).xpath('//*[@id="mw-content-text"]'))
        tags=[x for x in root.xpath('.//p|.//*[contains(@class,"thumbcaption")]')if x.text_content().strip()]
        assert [x.sourceline for x in tags]==loc
        for i,tag in zip(range(1,74,2),tags):
            text=tag.text_content().strip()
            assert src[i]==('〔图注 '+text+'〕'if i==19 else text)
        imgs=root.xpath('.//img')
        assert [x.sourceline for x in imgs]==[454,482]
        assert imgs[0].getparent().get('href')==imgs[1].getparent().get('href')and imgs[0].getparent().get('href')
        warns={x.sourceline:x.text_content().strip()for x in root.xpath('.//li')}
        assert TITLE in warns[444] and '不适合未满15岁的读者'in warns[444]
        assert '可能' in warns[445] and '不适感' in warns[446]
        assert '已满当地法律许可年龄,且心智成熟后,再来阅览'in warns[447]
    result=[['编号','旧库行','回放HTML行','065稿行','回放正文SHA256或图注规范化SHA256','065稿行SHA256','复核']]
    notes={5:'连续句号转省略号',17:'末句尾11字与图注一致',19:'图注与上段对应，图未取得',21:'由包围转入示警',41:'营部及出援人数',43:'接防及交接指挥权',47:'军官称谓，连续句号转省略号',51:'人物指称及称呼',55:'约定称呼',61:'旧页末半角双引号至065存本已收闭引号',67:'称呼复见',69:'成人内容提示',71:'成人内容提示，第96至99位为时长',73:'营救结果及升迁，段尾逗号改句号'}
    for r,line in zip(oldlines,loc,strict=True):
        i=int(r['存本行'])
        assert int(r['旧页行'])==i+33 and sha(a[i])==r['存本行SHA256']and sha(b[i])==r['校后行SHA256']
        if i!=19:assert sha(src[i])==r['旧页行SHA256']
        result.append([K,i+33,line,i,sha(src[i]),sha(b[i]),notes.get(i,'文字核合')])
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('private','public','--snap','--original'):ap.add_argument(k,type=Path)
    args=ap.parse_args()
    out=verify(args.private,args.public,args.snap,args.original)
    with (HERE/'caption-229.csv').open(encoding='utf-8-sig',newline='')as f:
        assert list(csv.reader(f))==[list(map(str,r))for r in out]
    print('2625 核37段含1条图注，065稿3,673字，H。回放复验',bool(args.snap),'旧库复验',bool(args.original))
