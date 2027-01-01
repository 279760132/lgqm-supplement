"""验证灰机历史页疑点。只读离线校验，首参原书库，次参授权私存目录。"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

if not __debug__:
    raise SystemExit('请打开断言')
HERE = Path(__file__).resolve().parent
REV = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
ISSUES = {
    'S0775': [(72,303,2,'问答末段双星')],
    '2916': [(39,1,3,'序言首字仍为需'), (39,101,6,'两处否定情态词均在')],
    '2381': [(58,94,4,'应答仍为四个半角问号')],
    '2640': [(49,1,3,'首位仍为半角问号')],
    '2267': [(158,120,3,'钢材等级三星')],
    '2314': [(56,21,4,'第二书名四星')],
    '2395': [(99,52,2,'《过明论》首处双星'), (101,22,2,'《过明论》次处双星')],
    '2218': [(241,127,2,'总路线前双星')],
    '2378': [(359,5,2,'感叹句双星')],
    '2370': [(155,2,3,'第八楼第六段对应三星')],
    '2776': [(103,29,4,'刊名四星')],
    '2599': [(273,180,7,'第二次纪年仍无月数')],
    '2632': [(71,166,2,'病例前壁双星'), (93,257,2,'病例后穹隆双星'), (97,126,2,'发言双星')],
    'S0443': []
}


def sha(s):
    return hashlib.sha256(s if isinstance(s,bytes) else s.encode()).hexdigest()


def parse(body):
    from lxml import html
    text = body.decode('utf-8')
    outer = html.fromstring(text).get_element_by_id('mw-content-text')
    parts = outer.xpath('.//*[@class="mw-parser-output"]')
    node = parts[0] if parts else outer
    lines = node.text_content().splitlines()
    head = node[0].text_content().strip()
    revision = re.search(r'"wgRevisionId":(\d+)',text)[1]
    return lines,head,revision


def match(old,new):
    return old[:1] and old.replace("'''",'') == new


def orig(repo,name):
    path = 'data/wikitext/'+name+'.txt'
    data = subprocess.check_output(['git','-C',str(repo),'show',REV+':'+path])
    return data.decode().splitlines()


def extract(root,repo):
    for code,points in ISSUES.items():
        q=(root/(code+'.json')).read_bytes()
        result=json.loads(q)
        doc={'编号':code,'检索':result}
        if points:
            b=(root/(code+'.tmp')).read_bytes()
            lines,head,revision=parse(b)
            title=unquote_page(result)
            old=orig(repo,title)
            selected={}
            for n,*_ in points:
                j,=[j for j,x in enumerate(lines,1) if match(old[n-1],x)]
                selected[str(j)]=lines[j-1]
            doc.update(页面SHA256=sha(b),修订=revision,页首=head,疑点行=selected)
        yield doc


def unquote_page(result):
    from urllib.parse import unquote
    link=result['url']
    assert link.startswith('https://lgqm.huijiwiki.com/wiki/')
    return unquote(link.split('/wiki/')[-1]).replace('_',' ')


def rows(data,repo):
    assert list(ISSUES)==[p['编号'] for p in data]
    for doc in data:
        code=doc['编号']
        result=doc['检索']
        title=unquote_page(result)
        url=result['url']
        hit=result['archived_snapshots']
        rec=dict(编号=code,页面=title,检索地址=url,历史地址='',修订号='',旧页行='',原位='',快照行='',快照位='',宽度='',结论='',旧行SHA256='',快照行SHA256='',页面SHA256='')
        if not ISSUES[code]:
            assert not hit
            yield dict(rec,结论='本次原址查询未返回快照')
            continue
        found=hit['closest']
        assert found['available'] and str(found['status'])=='200'
        dest=found['url'].replace('http://web.archive.org/','https://web.archive.org/')
        assert dest.startswith('https://web.archive.org/web/'+found['timestamp']+'/')
        assert '版权归《临高启明》版权方和同人作者所有' in doc['页首']
        assert re.fullmatch('[0-9a-f]{64}',doc['页面SHA256'])
        old=orig(repo,title)
        for n,i,w,why in ISSUES[code]:
            a=old[n-1]
            (j,b),=[(j,x) for j,x in doc['疑点行'].items() if match(a,x)]
            pos=len(a[:i-1].replace("'''",''))+1
            assert len(a[i-1:i-1+w])==w and a[i-1:i-1+w]==b[pos-1:pos-1+w]
            yield dict(rec,历史地址=dest,修订号=doc['修订'],旧页行=str(n),原位=str(i),快照行=j,快照位=str(pos),宽度=str(w),结论=why,旧行SHA256=sha(a),快照行SHA256=sha(b),页面SHA256=doc['页面SHA256'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=Path)
    p.add_argument('private',type=Path)
    p.add_argument('--html',type=Path,help='可选，逐页以当批原始HTML和查询响应复验截行')
    args=p.parse_args()
    blob=(args.private/'wayback-121.json').read_bytes()
    assert sha(blob)=='af3b26277db5cfc67243e6171242e7aed2877ce7e872bf8a8db58f17e06fba26'
    docs=json.loads(blob)
    if args.html:
        assert list(extract(args.html,args.original))==docs
    out=list(rows(docs,args.original))
    expected=list(csv.DictReader((HERE/'wayback-121.csv').open(encoding='utf-8-sig')))
    assert out==expected
    print(len(docs),'项，核同位置',sum(bool(r['旧页行']) for r in out))
