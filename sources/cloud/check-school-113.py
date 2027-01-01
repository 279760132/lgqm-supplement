"""2370 历史快照与 027 稿逐楼校验。无网络请求，不回显正文。"""
import argparse
import csv
import hashlib
import html
import json
import re
from pathlib import Path

URL = 'https://web.archive.org/web/20201020033617/https://tieba.baidu.com/p/5092175280'
PIDS = [106651787163,106651828419,106651850149,106651868264,106651902335,106651926226,106651944750,106651959596]
TIMES = ['2017-04-27 20:'+x for x in ['14','16','17','18','19','20','21','21']]
ENDS = [(1,3),(1,13),(15,25),(27,41),(43,51),(53,67),(69,85),(87,123)]
AUTHOR = '落洛的萧'


def sha(s):
    return hashlib.sha256(s if isinstance(s,bytes) else s.encode()).hexdigest()


def extract(page):
    s = Path(page).read_text(encoding='utf-8')
    assert '5092175280' in s and '《广州女学堂》' in s
    field = {}
    for m in re.finditer(r"""data-field=(['"])(.*?)\1""",s,re.S):
        try:
            j = json.loads(html.unescape(m[2]))
        except ValueError:
            continue
        if not isinstance(j,dict) or not isinstance(j.get('content'),dict):
            continue
        c=j['content']
        pid=c.get('post_id')
        if pid in PIDS:
            assert j['author']['user_name']==AUTHOR and str(c['thread_id'])=='5092175280'
            assert c['post_no']==PIDS.index(pid)+1
            field[pid]=c['content']
    assert set(field)==set(PIDS)
    result=[]
    for k,pid in enumerate(PIDS):
        m=re.search(r'<div id="post_content_'+str(pid)+r'"[^>]*>(.*?)</div>',s,re.S)
        raw=m[1].strip()
        assert raw==field[pid] and set(re.findall('<[^>]+>',raw))=={'<br>'}
        t=re.findall(r'2017-04-27 \d\d:\d\d',s[m.end():s.index('post_content_',m.end())])[0]
        assert t==TIMES[k]
        result.append({'pid':pid,'author':AUTHOR,'floor':k+1,'published':t,'source':URL+'#post_content_'+str(pid),'content':raw})
    return result


def build(pri, page=None):
    base=Path(pri)/'cloud/027/2370'
    raw=(base/'00 存本.txt').read_bytes()
    full=(base/'02 整理正文.txt').read_bytes()
    note=(base/'附录/001.txt').read_bytes()
    assert sha(raw)=='414a57d395d6adcc455effd361987a6c6b6fda331b7babc3af535a08d56fd827'
    assert sha(full)=='d827078010f48f7eab269bd4efd907f843045a18c918a5b3beb363af5a64c184'
    assert sha(note)=='e10ece62cecdd59e6312f3013b327ae3d2350ecbe19672588c76827ca29461ce'
    assert full==(base/'分章/001.txt').read_bytes()
    text=full.decode()
    orig=raw.decode()
    assert orig.count('“三百六十行”')==1 and orig.replace('“三百六十行”','‘三百六十行’')==text
    assert '“三百六十行”' in orig.splitlines()[62]
    assert orig.splitlines()[96].startswith('“***') and orig.count('***')==1
    assert orig.splitlines()[96]==(base/'对照/旧页.txt').read_text().splitlines()[154]
    assert '完结了' in note.decode().splitlines()[0] and '外一篇' in note.decode().splitlines()[2]
    parts=[]
    annex=[('作者说明',note.decode())]
    rows=[['编号','作者','原楼','PID','原页发文时间','用途','起行','止行','段数','非空白字符','原发内容HTMLSHA256','分件SHA256','快照定位']]
    encoded=[]
    for k,(a,b) in enumerate(ENDS):
        source=orig if k else note.decode()
        raw_post='<br>'.join(source.splitlines()[a-1:b:2])
        u=URL+'#post_content_'+str(PIDS[k])
        encoded.append({'pid':PIDS[k],'author':AUTHOR,'floor':k+1,'published':TIMES[k],'source':u,'content':raw_post})
        if k:
            chunk=''.join(text.splitlines(keepends=True)[a-1:b+(k<7)])
            parts.append(('原帖第'+str(k+1)+'楼',chunk))
        else:
            chunk=note.decode()
        rows.append([2370,AUTHOR,k+1,PIDS[k],TIMES[k],'正文' if k else '附录',a,b,(b-a)//2+1,len(''.join(chunk.split())),sha(raw_post),sha(chunk),u])
    assert len(parts)==7 and ''.join(s for _,s in parts).encode()==full
    if page:
        path=Path(page)
        records=json.loads(path.read_text()) if path.suffix=='.json' else extract(path)
        assert records==encoded
        assert ('\n\n'.join(r['content'].replace('<br>','\n\n') for r in records[1:])+'\n').encode()==raw
    return text,parts,annex,rows


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pri',type=Path)
    p.add_argument('--page',type=Path,help='本地快照 HTML 或作者八楼 JSON')
    p.add_argument('--result',type=Path,help='已分件稿目录')
    a=p.parse_args()
    text,parts,annex,rows=build(a.pri,a.page)
    with Path(__file__).with_name('school-113.csv').open(encoding='utf-8-sig',newline='') as f:
        assert list(csv.reader(f))==[list(map(str,r)) for r in rows]
    if a.result:
        assert (a.result/'02 整理正文.txt').read_bytes()==text.encode()
        for i,(_,s) in enumerate(parts,1):
            assert (a.result/f'分章/{i:03}.txt').read_bytes()==s.encode()
        assert (a.result/'附录/001.txt').read_bytes()==annex[0][1].encode()
    print('2370 7件62段3932字，按序拼合一致，已比对来源',bool(a.page),'已比分件',bool(a.result))
