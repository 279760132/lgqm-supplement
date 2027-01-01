"""离线核第188批。参数为私存根、旧书库根、可选的本批查询回执。"""
from pathlib import Path
import csv, hashlib, json, re, subprocess, sys

def hs(t):
    return hashlib.sha256(t.encode()).hexdigest()

def table(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def verify(v, original, receipts=None):
    v=Path(v)
    old='a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/澳宋外传——顺天人在广州.txt'
    raw=subprocess.check_output(['git','-C',str(original),'show',old]).decode().splitlines()
    p=v/'cloud/029/2575'
    story=(p/'02 整理正文.txt').read_text().splitlines()
    notes=(p/'附录/001.txt').read_text().splitlines()
    assert raw[403]+'”'==story[308] and '把孩子接来' in story[308]
    assert raw[1465]==notes[16] and all(a in notes[16] for a in ('潘家小孩','剧情写完','伏笔算是废了'))
    assert raw[918]=='==第八章 暗涌==' and raw[1003]=='==第十章 春忙=='
    assert story[732]=='第八章 暗涌' and story[802]=='第十章 春忙'
    assert raw[16:26]==(p/'对照/旧页17.txt').read_text().splitlines()[:10]
    r=Path(receipts) if receipts else v/'cloud/188/receipts-188.json'
    data={}
    for batch,fn,n in [('132',v/'cloud/132/shuntian-132.json',5),('188',r,7)]:
        records=json.loads(fn.read_text())
        assert len(records)==n
        for z in records:
            assert z['archived_snapshots']=={} and z['url'] not in data
            data[z['url']]=(batch,hs(json.dumps(z,sort_keys=True,separators=(',',':'))))
    rows=[]
    def add(k,ref,label,url,proof):
        batch,digest=data.pop(url)
        rows.append(dict(zip(('编号','目录位置','目录标示','目标原址','回执归档批次','回执状态','原据行SHA256','回执规范JSON_SHA256'),
                             [k,ref,label,url,batch,'未返回快照',proof,digest])))
    for n,section in enumerate(['首篇未编号','2','3','4','5','6','7','8','10+11','12+13+14+尾声'],17):
        a=raw[n-1]
        u=re.search(r'https://zhuanlan\.zhihu\.com/p/\d+',a)[0]
        assert a.endswith('广州]' if n==17 else '广州（'+section+'）]')
        add('2575',f'旧页{n}',section,u,hs(a))
    q=v/'cloud/151/S0897'
    orig={int(a['页源行']):a for a in table(q/'原件/16683.csv')}
    assert '黄岩蜜桔' in orig[444]['原文净段'] and '改编' in orig[444]['原文净段']
    x=orig[477]['原文净段']
    y=(q/'02 整理正文.txt').read_text().splitlines()[12]
    assert x[197:199]==y[197:199]=='**' and x[184:213]==y[184:213]
    add('S0897','修订16683行444','贴吧原帖','https://tieba.baidu.com/p/5277547577',orig[444]['单行HTML原字节SHA256'])
    index,=(v/'library').glob('*/核对/论坛备份全目.csv')
    item,=[a for a in table(index) if a['主题号']=='973']
    assert item['页面题名']=='黄岩蜜桔' and item['列表页']=='14'
    add('S0897','官坛备份目录页14','同题帖973',item['链接'],hs(','.join(item.values())))
    assert not data
    return rows

if __name__=='__main__':
    rows=verify(*sys.argv[1:])
    assert rows==table(Path(__file__).with_name('origins-188.csv'))
    print('第188批核对12项通过。2575支线弃写与缺章分核，S0897双星仍在。')
