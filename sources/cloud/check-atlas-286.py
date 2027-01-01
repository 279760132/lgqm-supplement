"""python3 check-atlas-286.py 私存根 补遗根 原书库根。只读三个工作树，离线核图题和所在行。"""
import csv
import hashlib
import io
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote

K='S0261'
BASE='e34883b89e9d33e6a518daaa37440b2459e5e10e'
ORIG='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
BOOK='data/wikitext/帝国化学工业传奇.txt'
MAPS={
 2145:(5953,'1024','8',89,'甘泉岛地理位置','候选。图注仅称岛礁位置，未指明具体岛礁'),
 2147:(5951,'1024','8',87,'甘泉岛建设规划','地名及规划图题相合，简称对应'),
 2163:(3074,'1023','0005',23,'现在是1637.05，巴拉望岛占领区如下','年月、地名和图题相合')}
def sha(x):
    return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()

def at(repo,commit,path):
    return subprocess.check_output(['git','-C',str(repo),'show',commit+':'+path])

def read(path):
    with path.open(encoding='utf-8-sig',newline='')as f:
        return list(csv.DictReader(f))

def verify(v,p,o):
    if not __debug__:raise SystemExit('请勿停用断言')
    a=at(p,BASE,'production/list.csv')
    jobs={r['编号']:r for r in csv.DictReader(io.StringIO(a.decode('utf-8-sig')))}
    assert jobs[K]['版本指纹']=='ff2584060f44' and jobs[K]['可开始制作']=='待核'
    assert {k for k,r in jobs.items()if '风起逍遥'in r['作品']}=={K,K+'-02','2862'}
    assert all(jobs[k][field]=='未见' for k in [K,K+'-02','2862'] for field in ['已生成音频','已制成视频','已上传B站'])
    assert all(jobs[k]['已生成音频']=='是'for k in ['1023','1024'])
    c=p/'sources/cloud'
    orig={int(r['顺序']):r for r in read(p/'sources/collection-12-parts.csv')if r['编号']==K and r['分区']=='正文'}
    ep={int(r['分件']):r for r in read(c/'episodes-040.csv')if r['编号']==K}
    home,=v.glob('library/*官坛十二辑/分书/S0261 *')
    chunks=[f.read_bytes()for f in sorted((home/'分件').glob('*.txt'))]
    assert len(chunks)==len(orig)==len(ep)==18
    old=b'\n'.join(chunks)
    assert old==(home/'02 校读正文.txt').read_bytes()
    assert sha(old)=='6d8f656f421e2766f4286e556232d9812ea938c19dfa74ca133bb9692f85d8ea'
    for n,b in enumerate(chunks,1):
        assert sha(b)==orig[n]['分件 SHA-256']==ep[n]['分件SHA256']
        assert ep[n]['发文号']==orig[n]['发文号或旧稿定位']
        assert orig[n]['阅读地址'].endswith('#pid'+ep[n]['发文号'])
    chunks[6]=(v/'cloud/085/S0261/007 校后.txt').read_bytes()
    new=b'\n'.join(chunks)
    assert sha(new)=='ff2584060f44989e1381aea6abf44925ac417c91494373823ba84932dcea9bf9'
    s=old.decode().splitlines()
    t=new.decode().splitlines()
    assert len(s)==2691 and len(t)==2675 and s[1054:]==t[1038:]
    assert all(term in s[n-1] for n,term in [(473,'本地地图'),(487,'地图'),(509,'讨论完'),(513,'他俩'),(515,'巴特尔'),(2143,'中建岛'),(2143,'甘泉岛'),(2149,'回归正题'),(2153,'巴拉望岛'),(2159,'外劳'),(2165,'巴拉望'),(2625,'地图上')])
    assert all(s[2630+2*i].startswith('（%d）'%(i+1)) for i in range(20))
    assert '岛礁位置' in s[2144] and '甘泉岛规划' in s[2146] and '1637.05时，巴拉望岛占领区如下' in s[2162]
    assert all('图源齐楚秦元老同人'in s[i-1]for i in MAPS)
    assert s[510]=='wiki上的国民军骑兵图'
    wiki=at(o,ORIG,BOOK)
    assert sha(wiki)=='a41f3bfedfe9df95a56380ad810de0bfcf40779e4eca72f61a85a7649ec8f11d'
    w=wiki.decode().splitlines()
    assert 'QDD'in w[14] and 'thread-2848-'in w[17]and 'thread-3492-'in w[18]
    assert '天若有情天亦老'in w[3049] and '南海天堂'in w[5855]
    lib,=v.glob('library/*总集/底稿索引.csv')
    books=read(lib)
    x=[['编号','分件','发文号','原件行','原正文行','085整理行','类别','原注SHA256','来源']]
    y=[['编号','原正文行','085整理行','参照卷','原序','参照件行','原书库行','参照图题','文件名','判断','参照件SHA256','原书库行SHA256','出处']]
    for i,line in enumerate(s,1):
        if '图源'not in line and '国民军骑兵图'not in line:continue
        n,=[n for n,r in ep.items()if int(r['原起行'])<=i<=int(r['原止行'])]
        local=i-int(ep[n]['原起行'])+1
        j=i if i<1039 else i-16
        assert line==chunks[n-1].decode().splitlines()[local-1]==t[j-1]
        tag=('灰机维基骑兵图，未定具体图版' if i==511 else '齐楚秦同人地图' if i in MAPS else '只署平台，未载图号' if '图源B站'in line else '网络，无题' if line=='（图源网络）' else '网络，具题')
        if tag.startswith('网络'):assert '图源网络'in line
        x.append([K,n,ep[n]['发文号'],local,i,j,tag,sha(line),orig[n]['阅读地址']])
        if i in MAPS:
            h,vol,seq,row,title,note=MAPS[i]
            r,=[r for r in books if (r['卷号'],r['原序'])==(vol,seq)]
            body=(lib.parent/r['文件']).read_bytes()
            assert r['作者']=='QDD' and sha(body)==r['SHA256']
            assert title==body.decode().splitlines()[row-1] and title in w[h-1]
            fname=re.match(r'\[\[(?:File|Image):([^|]+)\|',w[h-1]).group(1)
            url=f'https://github.com/lzjluzijie/lgqm/blob/{ORIG}/{quote(BOOK)}#L{h}'
            y.append([K,i,j,vol,seq,row,h,title,fname,note,sha(body),sha(w[h-1]),url])
    assert [n[4]for n in x[1:]]==[511,1905,2047,2117,2145,2147,2163,2209,2259,2321,2343,2499,2545,2571,2581,2583,2585,2587,2599]
    assert len(y)==4 and sum(n[6]=='网络，无题'for n in x)==4
    assert sum(n[6]=='网络，具题'for n in x)==10
    return {'atlas-286.csv':x,'atlas-links-286.csv':y}

if __name__=='__main__':
    for name,result in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name).open(encoding='utf-8-sig',newline='')as f:
            assert [list(map(str,row))for row in result]==list(csv.reader(f))
    print('S0261原18件与085版、19条显式图注、3条原书库图题及项目旧稿定位通过。未验证图像字节。')
