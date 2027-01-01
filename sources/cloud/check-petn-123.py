"""2159 离线校验。命令行只读，可另验第123批取得的灰机快照。"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import unicodedata

if not __debug__:
    raise SystemExit('请打开断言')
HERE = Path(__file__).resolve().parent
BASE = '1386a2c8651dd7f47ab1fccebc4e35cece8bb0110c155cb016c0e11fb5682309'
FINAL = '9da8f3120faeae2922ad17ff4ea55954fb2ff1cc17d764cf457cbdf8d1286f22'
HTML = '58c2fdd1d1dff8a4eb4996ba06565dacffa51659f0fa61530af106c43a515702'
WIKI = 'https://web.archive.org/web/20220117191001/https://lgqm.huijiwiki.com/wiki/%E4%BC%8F%E6%B3%A2%E5%86%9B%E7%89%B9%E5%8C%96%E8%81%94%E7%9A%84%E9%BB%8E%E6%98%8E'
STARTS = [54,74,93,128,176,197,212,236,266,299,333,371,401,446,527,567,604,626,649,681,706,735,767]
BODY_ENDS = {9:289,11:355,12:392,13:424,14:484,15:558,16:590,18:642,19:671,22:757}
REPLIES = [(433,443),(561,564),(591,601),(643,646),(673,678)]
NOTES = [('创作说明与完结声明',45,51),('第九节后记及配图提示',292,292),
         ('第十一节补充',358,368),('第十二节补充',394,396),('第十三节补充',425,429),
         ('第十四节补充',487,524),('第二十二节附录题签',762,762)]
DETAILS = [735,736,737,738,739,740,742,743,744,745,746,747,748,749,750,753,754,755,756,757]
SLOTS = [741,751,752,758,759,763,764]


def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()


def write_csv(rows):
    out = io.StringIO()
    w = csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode('utf-8-sig')


def read_csv(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def joined(s):
    return ''.join(s.split())


def size(b):
    return len(joined(b.decode()))


def extract(path):
    from lxml import html
    raw = path.read_bytes()
    assert sha(raw)==HTML
    s=raw.decode()
    assert '"wgRevisionId":28085' in s
    root=html.fromstring(s).get_element_by_id('mw-content-text')
    node=root.xpath('.//*[@class="mw-parser-output"]')[0]
    lines=node.text_content().splitlines()
    assert len(lines)==798
    refs=[]
    for i,x in enumerate(node.xpath('.//img'),1):
        url=x.get('src')
        assert url.startswith('https://web.archive.org/web/20220117191001im_/https://')
        refs.append([i,x.get('width'),x.get('height'),url,bool(x.xpath('ancestor::blockquote'))])
    assert len(refs)==38
    hdr,=[h for h in node.xpath('.//h2') if h.text_content()==lines[734]]
    section=[]
    for element in hdr.itersiblings():
        if element.tag=='h2':
            break
        if isinstance(element.tag,str):
            section.append(element)
    assert [x.get('src') for t in section for x in t.xpath('.//img')]==[r[3] for r in refs[31:]]
    assert section[-1].tag=='blockquote' and section[-1].text_content().strip()==lines[761]
    assert all(t.tag=='p' for t in section[:-1])
    for i,image in enumerate(node.xpath('.//img'),1):
        if i>=32:
            image.text='[IMG]'+str(i)
    marked=node.text_content().splitlines()
    assert [marked[n-1] for n in SLOTS]==['[IMG]'+str(i) for i in range(32,39)]
    skipped={n:sha(lines[n-1]) for a,z in REPLIES for n in range(a,z+1) if lines[n-1].strip()}
    for n in skipped:
        lines[n-1]=''
    data=dict(页面=WIKI,修订=28085,页面SHA256=HTML,选行=lines,图址=refs,另复原行SHA256=skipped)
    return (json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode()


def tables(repo,original,wiki,raw,part_bytes,extra):
    assert sha(raw)==BASE and b'\n'.join(part_bytes)==raw
    assert sha(wiki)=='a988e8a0dceb202ca4951e35d4db7cf9a6bba713429fc4b22f6160db06ee0e70'
    data=json.loads(wiki)
    lines=data['选行']
    assert data['页面SHA256']==HTML and data['修订']==28085 and data['页面']==WIKI
    assert '版权归《临高启明》版权方和同人作者所有' in lines[1]
    assert 'PETNrdx' in lines[4] and '完结' in lines[10] and '黎明篇完成' in lines[50]
    legacy=subprocess.check_output(['git','-C',str(original),'show','a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/伏波军特化联的黎明.txt']).decode().splitlines()
    old=raw.decode().splitlines()
    assert old[254]==lines[193]==legacy[314] and old[254].count('*')==4
    assert all('V123'in x for x in [old[286],old[456],legacy[360],legacy[542],lines[314]])
    assert all('V132'in x for x in [old[538],lines[218],lines[371]])
    assert [m.start()+1 for m in re.finditer('&#8194;',old[1030])]==[30,49,106]
    assert old[1030].replace('&#8194;','\u2002')==lines[742]
    fixed=[b.replace(b'&#8194;','\u2002'.encode()) for b in part_bytes]
    full=b'\n'.join(fixed)
    assert size(full)==38504 and sha(full)==FINAL
    assert full.replace('\u2002'.encode(),b'&#8194;')==raw
    forum=[r for r in read_csv(repo/'sources/forum-chapters.csv') if r['编号']=='2159']
    assert len(forum)==24 and sha(extra)==forum[-1]['校读分件 SHA-256']
    work={'00 存本.txt':raw,'02 整理正文.txt':full,'对照/灰机.json':wiki}
    chapters=[]
    comparison=[]
    a=1
    for j,(b,c,r,first,last) in enumerate(zip(part_bytes,fixed,forum[:-1],STARTS,STARTS[1:]+[799],strict=True),1):
        assert sha(b)==r['校读分件 SHA-256'] and int(r['顺序'])==j
        count=len(c.decode().splitlines())
        chapters.append(dict(编号='2159',顺序=j,分件名=r['题头或定位'],起行=a,止行=a+count-1,非空白字符=size(c),SHA256=sha(c),来源=r['阅读地址']))
        work[f'分章/{j:03}.txt']=c
        end=BODY_ENDS.get(j,last-1)
        while not lines[end-1].strip():
            end-=1
        wk=joined(''.join(lines[first-1:end]))
        clean=wk
        note='去空白后字面同'
        if j==2:
            clean=clean.replace('奈何世事无常','奈何世事无常。。。',1)
            note='论坛标题末三句号保留'
        if j in (7,12):
            assert wk.count('（元技委——搬运工注）')==1
            clean=clean.replace('（元技委——搬运工注）','')
            note='搬运工插注只在对照存本中保留'
        if j==7:
            clean=clean.replace('V132包间','V123包间',1)
            note+='，219行包间号据官坛287与旧361保留V123'
        if j==22:
            note='只解三处空格实体，题图说明保留，末附录题签另列'
        if j==5:
            note='194行四星与官坛255、旧315同'
        assert clean==joined(c.decode()),j
        comparison.append(dict(编号='2159',节=j,发文号=r['章节号或发文号'],官坛起行=a,官坛止行=a+count-1,灰机起行=first,灰机止行=end,原件SHA256=sha(b),灰机去空白SHA256=sha(wk),处理=note,官坛地址=r['阅读地址']))
        a+=count+1
    annex=[]
    for j,(heading,start,end) in enumerate(NOTES,1):
        v=('\n'.join(lines[start-1:end])+'\n').encode()
        if j==3:
            assert joined(v.decode())==joined(extra.decode())
            v=extra
        work[f'附录/{j:03}.txt']=v
        annex.append(dict(编号='2159',顺序=j,分件名=heading,非空白字符=size(v),SHA256=sha(v),来源=forum[-1]['阅读地址'] if j==3 else WIKI))
    pieces=[]
    for i,j in zip(range(1017,1056,2),DETAILS,strict=True):
        x,y=old[i-1],lines[j-1]
        assert joined(x.replace('&#8194;','\u2002'))==joined(y)
        note='逐字同' if x==y else '空格位置或类型不同，沿官坛' if i!=1031 else '三处字符实体解码为U+2002'
        pieces.append(dict(编号='2159',发文号='532287102',官坛行=i,灰机行=j,原行SHA256=sha(x),灰机行SHA256=sha(y),处理=note))
    assert sum(r['处理']=='逐字同' for r in pieces)==17
    figures=[]
    for (i,w,h,url,quote),pos in zip(data['图址'][31:],SLOTS,strict=True):
        assert not lines[pos-1].strip() and quote==(i>=37)
        figures.append(dict(编号='2159',图片序=i,空行位=pos,分区='附录' if quote else '正文',标签宽度=w,标签高度=h,历史地址=url,本批回读='HTTP 404，未取图'))
    work['目录.csv']=write_csv(chapters)
    normalized=re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',full.decode()).casefold())
    ed=[dict(编号='2159',作品='伏波军特化联的黎明',署名='PETNrdx',分件数=23,基线字符=size(raw),基线SHA256=sha(raw),整理字符=size(full),整理SHA256=sha(full),归一SHA256=sha(normalized))]
    return work,dict(chapters=chapters,annex=annex,editions=ed,petn=comparison,petn22=pieces,petnimg=figures)


def build(repo,original,pri,wiki):
    root,=pri.glob('*/*/分书/2159 *')
    manuscript=next(root.glob('02 *.txt')).read_bytes()
    parts=[p.read_bytes()for p in sorted(root.glob('分件/*.txt'))]
    note=next(root.glob('附录/001 *.txt')).read_bytes()
    return tables(repo,original,wiki,manuscript,parts,note)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=Path)
    p.add_argument('private',type=Path)
    p.add_argument('--public',type=Path,default=HERE.parents[1])
    p.add_argument('--batch',type=Path)
    p.add_argument('--html',type=Path)
    args=p.parse_args()
    batch=args.batch or args.private/'cloud/123'
    dest=batch/'2159'
    witness=(dest/'对照/灰机.json').read_bytes()
    if args.html:
        assert extract(args.html)==witness
    work,records=build(args.public,args.original,args.private,witness)
    for name,expected in work.items():
        assert (dest/name).read_bytes()==expected,name
    for name,expected in records.items():
        actual=[r for r in read_csv(HERE/(name+'-123.csv')) if r['编号']=='2159']
        assert actual==[{k:str(v)for k,v in r.items()}for r in expected],name
    print('2159 全23节、7附录、22节20个非空行与7个图位验证通过')
