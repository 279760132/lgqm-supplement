"""第167批，依次传北朝库、授权私存库，可选传原始 thread.jsonl.gz。只读。"""
from pathlib import Path
import csv, gzip, hashlib, json, re, subprocess, sys
from functools import lru_cache
if not __debug__:
    raise SystemExit('请启用断言')
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
R='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
# 编号、北朝帖、发文号、发言头、正文行、日期、命中短项、校核说明
Q='2460-25'
Z='2599'
P=[
 (Q,678632,9341940,36,38,'2016-12-13 20:17:58','被xx','议和讨论另复，079对照仅止26行'),
 (Q,671638,9354111,2228,2270,'2016-12-17 10:09:31','被xx','080稿527行189至190位，前帖同句'),
 (Q,671638,9354009,2072,2100,'2016-12-17 09:43:18','xx方','080稿405行28至29位，木料数量占位'),
 (Q,700072,9984448,178,186,'2017-5-13 11:17:03','16xx年','同署后帖，年份后两位'),
 (Q,724328,10853441,2428,2492,'2017-11-22 20:16:50','第xx版','同署后帖，版序留位'),
 (Q,671638,9321960,1790,1822,'2016-12-8 15:24:25','几座后','080稿155行139至141位，未明所指'),
 (Z,762399,12026898,1896,1898,'2018-7-23 15:03:10','1637年的月','011稿257行180位起，日期前有段首式空白'),
 (Z,762399,12027948,1938,1940,'2018-7-23 19:14:35','1637年的月','读者转引，日期前同组空白'),
 (Z,762399,12027965,1950,1954,'2018-7-23 19:16:15','1637年的月','作者转引，日期在引用块内')]
def sh(s):
    return hashlib.sha256(s.encode()).hexdigest()
def compact(s):
    return ''.join(s.split())
def verify(north,v):
    @lru_cache(None)
    def page(t):
        return ['']+subprocess.check_output(['git','-C',str(north),'show',N+':content/beichao/'+str(t)+'.md']).decode().splitlines()
    rows=[['编号','主题','发文号','署名','时间','发言头行','北朝行','短项起位','短项','原行SHA256','核对结论','地址']]
    for k,t,p,h,i,d,token,note in P:
        a=page(t)
        author='表情生动泰瑞尔' if k==Q else ('没事乱溜达' if p==12027948 else 'duyiqun0203')
        assert a[h]==f'{author} 于 {d} 发表了：'
        assert not any('发表了：' in y for y in a[h+1:i]) and a[i].count(token)==1
        rows.append([k,t,p,author,d,h,i,a[i].index(token)+1,token,sh(a[i]),note,
                     f'https://github.com/lzjluzijie/beichao/blob/{N}/content/beichao/{t}.md#L{h}-L{i}'])
    d=v/'cloud/080/2460-25'
    t=(d/'02 整理正文.txt').read_bytes().decode()
    assert sh(t)=='3bfe4e0853e8dee965046cd84d9ca16aa35c41804d5fefffd08ba7acd426d960'
    assert t==''.join((d/f'分章/{i:03}.txt').read_bytes().decode() for i in range(1,7))
    a=['']+t.splitlines()
    assert [(i,m.start()+1) for i,l in enumerate(a) for m in re.finditer('xx',l)]==[(405,28),(527,189)]
    assert a[405][27:30]=='xx方' and a[527][187:190]=='被xx'
    old=(v/'cloud/079/2460-25/对照/同署征询和议条款.txt').read_bytes().decode()
    assert sh(old)=='ef39bb6ed148de932de732af178de7fd2639a16acd263894b156d580a56c2ebf' and 'xx' not in old
    e=page(678632)[38]; f=page(671638)[2270]
    common=compact(e[12:])
    assert common==compact(a[527][169:226]) and common in compact(f)
    assert e[11]!=a[527][168] and len(common)==54 and len(re.sub(r'\W','',common))==49
    assert a[155][138:141]=='几座后'
    for term,lines in [('大沽口',[155]),('王瑞相',[155]),('据点',[49,97]),('几座',[155,361]),('堡垒',[569])]:
        assert [i for i,l in enumerate(a) if term in l]==lines
    assert '沿海建立据点' in a[49] and '厦门' in a[97] and '几座岛屿' in a[361] and '一户人家' in a[569]
    original=(v/'cloud/011/2599/02 整理正文.txt').read_bytes().decode()
    trial=(v/'cloud/058/2599/候校稿.txt').read_bytes().decode()
    assert sh(original)=='bbb792073cb1891994137dc621ffa5385f31394eea8a3200553aaab198c7a59e'
    assert sh(trial)=='56abd26d946f78af505b07374db22e8125f76008c6d96a23bb7ef14729490e74'
    assert original.splitlines()[256][173:186]==' '*6+'1637年的月'
    assert trial==original.replace(' '*6+'1637年的月','\n\n1637年的月') and trial.splitlines()[258].startswith('1637年的月')
    return rows
def structure(raw):
    h=hashlib.sha256()
    target={p:(t,d,word) for k,t,p,header,line,d,word,note in P}
    pack={}
    with gzip.open(raw,'rb') as fh:
        for b in fh:
            h.update(b)
            if not b.strip() or not any(str(t).encode() in b for t in (671638,678632,724328,700072,762399)):continue
            thread=json.loads(b)
            for p in thread['posts']:
                pid=int(p['pid'])
                if pid not in target:continue
                tid,when,term=target[pid]
                assert int(thread['tid'])==tid and p['post_time']==when and pid not in pack
                c=p['content']
                if tid!=762399:assert term in re.sub(r'<blockquote.*?</blockquote>','',c,flags=re.S)
                pack[pid]=(p['uid'],c)
    assert h.hexdigest()==R and pack.keys()==target.keys()
    assert len({pack[p][0] for p,(t,d,word) in target.items() if t!=762399})==1
    assert pack[12026898][0]==pack[12027965][0]!=pack[12027948][0]
    space='&nbsp; &nbsp;&nbsp; &nbsp;'
    mark='</font></font><font face="宋体"><font size="3">'
    main=pack[12026898][1]
    assert [m.start()+1 for m in re.finditer(space,main)]==[106,305,720,1684,2420,2841]
    assert space+'1637年3月' in main and space+mark+'1637年的月' in main
    for p in (12027948,12027965):
        assert space+'1637年的月' in pack[p][1]
    assert '1637年的月' in re.search(r'<blockquote.*?</blockquote>',pack[12027965][1],re.S)[0]
    print('原始发文9条、同账号、日期与空白结构通过')
if __name__=='__main__':
    rows=verify(*map(Path,sys.argv[1:3]))
    with Path(__file__).with_name('placeholders-167.csv').open(encoding='utf-8-sig',newline='') as f:
        assert list(csv.reader(f))==[list(map(str,r)) for r in rows]
    print('北朝9处、2460-25六件及2599分段差异通过')
    if len(sys.argv)>3:structure(Path(sys.argv[3]))
