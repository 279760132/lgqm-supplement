"""只读核对 2370 读者题录与第110批项目表，未采集其他用户信息。"""
import csv
import html
import io
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

PREF='9df216b94733202a8593920ff8c958b63aa9bfde'
WREF='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
BASE='https://web.archive.org/web/20201020033617/https://tieba.baidu.com/p/5092175280'
GROUPS={18:'2283 2374 2792 S0733',19:'2340 2182 2565',21:'2755 2167 2289',22:'2396 2214 2504 2714',23:'2317 S0819 2869 2204 S0868 S0779 2190'}


def extract(page,pub,wiki):
    def git(path,ref,name):
        return subprocess.check_output(['git','-C',str(path),'show',ref+':'+name]).decode('utf-8-sig')
    prod={r['编号']:r for r in csv.DictReader(io.StringIO(git(pub,PREF,'production/list.csv')))}
    old=git(wiki,WREF,'data/wikitext/广州特别市第一实验小学.txt').splitlines()
    assert 'thread-670441' in old[7] and '教育部广州圈地行动' in old[7] and '670441' in prod['2374']['底稿依据']
    assert '715159' in prod['S0763']['底稿依据']
    rows=[['主题','原楼','PID','序号','题录','原列链接','对应项目号','项目题名','说明','快照定位']]
    s=Path(page).read_text(encoding='utf-8')
    found=False
    for m in re.finditer(r"""data-field=(['"])(.*?)\1""",s,re.S):
        try:
            j=json.loads(html.unescape(m[2]))
        except ValueError:
            continue
        if not isinstance(j,dict) or not isinstance(j.get('content'),dict):
            continue
        c=j['content']
        n=c['post_no']
        if n==17:
            assert c['post_id']==106719844533 and '请允许' in c['content']
            found=True
        if n not in GROUPS:
            continue
        assert str(c['thread_id'])=='5092175280'
        pid=c['post_id']
        raw=re.search(r'<div id="post_content_'+str(pid)+r'"[^>]*>(.*?)</div>',s,re.S)[1].strip()
        entries=re.findall(r'(\d+)、([^<]+)<br><a [^>]*href="[^"]+"[^>]*>([^<]*)</a>',raw)
        assert len(entries)==len(GROUPS[n].split())
        for k,(i,title,u) in zip(GROUPS[n].split(),entries):
            link=unquote(u)
            assert link.split('/wiki/')[-1]==title
            label=prod[k]['作品']
            if k=='2374':
                assert title in old[7]
                note='旧页第8行同题指向670441，区别于S0763'
            else:
                assert title in label
                note='仅核题录，未凭此确认取得正文' if k in ('2214','2190') else '项目已有同题或题名包含该条，未据题名推定同一版本'
            rows.append([2370,n,pid,i,title,link,k,label,note,BASE+'#post_content_'+str(pid)])
    assert found and len(rows)==22
    return rows


if __name__=='__main__':
    rows=extract(*sys.argv[1:])
    with Path(__file__).with_name('school-links-113.csv').open(encoding='utf-8-sig',newline='') as f:
        assert list(csv.reader(f))==[list(map(str,r)) for r in rows]
    print('2370 推荐五帖21题，2374早期题名证据核实')
