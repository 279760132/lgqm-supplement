"""离线核对目录、附注、疑字与历史图址。与 check-wayback-121.py 同目录。"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import runpy
from urllib.parse import unquote

if not __debug__:
    raise SystemExit('请打开断言')
HERE=Path(__file__).resolve().parent
first=runpy.run_path(str(HERE/'check-wayback-121.py'))
sha=first['sha']
OLD={
    'S0863':[(37,20),(39,21),(41,22),(43,23)],
    '2654':[(80,68),(84,70),(86,71),(104,81),(106,82)],
    '2178':[(1061,951),(1165,1045)],
    '2575':[(919,547),(1000,588),(1004,591)],
    '2795':[(274,185),(1144,629)],
    '2460-25':[(1656,970),(1909,1101),(2041,1169)],
    'S0877':[(1097,1208),(1107,1216),(1113,1223),(1119,1230),(1125,1237)],
    '2625':[], '2435':[], 'S0308':[]
}
MORE={'2178':[106,107],'2575':[32,33,589,590],'2625':[11,12,13,14]}
IMAGES={'2654':[1,2],'2178':[3],'2218':[2]}
NOTES={
    'S0863':'四段仍含疑字及单星。本页正文未见图片。',
    '2654':'五处含单位、温度和字母数字混排的行与旧页相同。两图未取到。',
    '2178':'目录第85项实指八十六，未见独立的八十五题头。护甲图未取到。',
    '2575':'目录第9项实指第十章，第八章尾与第十章之间仅空行。',
    '2795':'两组军名仍为双星。旧1144起首四星在HTML中渲染为四级列表。',
    '2460-25':'量词后的疑脱处与两处xx同旧页。',
    'S0877':'释义与所列四段共五处，日期和代称未解。',
    '2625':'内容区阅览提示明确未满15岁不宜，须达到当地法定年龄且心智成熟。继续核使用范围。',
    '2435':'未返回可用快照。','S0308':'未返回可用快照。'
}


def extract(root):
    from lxml import html
    for k in list(OLD)+['2218']:
        query=json.loads((root/(k+'.json')).read_bytes())
        row={'编号':k,'回执':query}
        if query['archived_snapshots']:
            blob=(root/(k+'.tmp')).read_bytes()
            lines,head,revision=first['parse'](blob)
            outer=html.fromstring(blob.decode()).get_element_by_id('mw-content-text')
            inner=outer.xpath('.//*[@class="mw-parser-output"]')
            node=inner[0] if inner else outer
            positions=[j for _,j in OLD.get(k,[])]+MORE.get(k,[])
            row.update(修订=revision,页首=head,页面SHA256=sha(blob),选行={str(j):lines[j-1] for j in positions})
            if k in ('2178','2575'):
                row['目录']=[x.text_content() for x in node.xpath('.//a[starts-with(@href,"#")]') if re.search('黑历史八十[四六五]|第[八九十]章',x.text_content())]
            if k=='2795':
                leaf,=[x for x in node.xpath('.//li') if x.text==lines[628]]
                row['祖先']=[x.tag for x in leaf.iterancestors()][:11]
            if k=='S0863':
                row['图数']=len(node.xpath('.//img'))
            if k in IMAGES:
                images=node.xpath('.//img')
                row['图址']=[images[i-1].get('src')for i in IMAGES[k]]
        yield row


def build(docs,repo):
    assert [r['编号'] for r in docs]==list(OLD)+['2218']
    for doc in docs:
        k=doc['编号']
        page=first['unquote_page'](doc['回执'])
        hit=doc['回执']['archived_snapshots']
        brief=dict(编号=k,旧页=page,修订号='',旧行='',快照行='',结论=NOTES.get(k,''),页面SHA256='',地址=doc['回执']['url'])
        if k in ('S0308','2435'):
            assert not hit
            yield brief
            continue
        found=hit['closest']
        assert found['available'] and found['status']=='200'
        assert '版权归《临高启明》版权方和同人作者所有' in doc['页首']
        new=doc['选行']
        pairs=OLD.get(k,[])
        if pairs:
            old=first['orig'](repo,page)
            for i,j in pairs:
                x=old[i-1].replace("'''",'').strip('=')
                if k=='2795' and i==1144:
                    assert x.startswith('****，') and doc['祖先'][:8]==['ul','li']*3+['ul','div']
                    x=x[4:]
                assert x==new[str(j)]
        if k=='2178':
            assert doc['目录']==[new['106'],new['107']]==['84 黑历史八十四','85 黑历史八十六']
        if k=='2575':
            assert doc['目录']==[new['32'],new['33']]==['8 第八章 暗涌','9 第十章 春忙']
            assert new['589']==new['590']==''
        if k=='2625':
            assert '不适合未满15岁' in new['11'] and '已满当地法律许可年龄' in new['14'] and '心智成熟' in new['14']
        if k=='S0863':
            assert doc['图数']==0
        brief.update(修订号=doc['修订'],页面SHA256=doc['页面SHA256'])
        if k!='2218':
            yield dict(brief,旧行='、'.join(str(i)for i,_ in pairs),快照行='、'.join(sorted(new,key=int)),地址=found['url'].replace('http://web.archive.org/','https://web.archive.org/'))
        if k in IMAGES:
            for i,link in zip(IMAGES[k],doc['图址'],strict=True):
                assert link.startswith('https://web.archive.org/web/'+found['timestamp']+'im_/')
                yield dict(brief,结论='页面第'+str(i)+'张图，存档回读HTTP 404，未取得图像',地址=link)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=Path)
    p.add_argument('private',type=Path)
    p.add_argument('--html',type=Path)
    args=p.parse_args()
    raw=(args.private/'snapshot-121.json').read_bytes()
    assert sha(raw)=='8244a95a836e0f6b7084ed58eb60b22c83989051f5d9035d0881973bfa7f5927'
    docs=json.loads(raw)
    if args.html:
        assert list(extract(args.html))==docs
    rows=list(build(docs,args.original))
    assert rows==list(csv.DictReader((HERE/'snapshot-121.csv').open(encoding='utf-8-sig')))
    print('旧页行比对',sum(map(len,OLD.values())),'历史图址',sum(map(len,IMAGES.values())),'条目',len(rows))
