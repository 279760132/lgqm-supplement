"""离线复核 S0739。依次传私存、补遗和北朝原库的根目录。"""
from pathlib import Path
import csv, hashlib, json, re, subprocess, sys
if not __debug__:
    raise SystemExit('请启用断言')
REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
FILE='content/beichao/739873.md'
LINK=f'https://github.com/lzjluzijie/beichao/blob/{REV}/{FILE}#L'
def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def verify(v,p,n):
    d=v/'cloud/005/S0739'
    f=(d/'02 整理正文.txt').read_bytes()
    assert sha(f)=='e072a512edcc86713aa6bfe3c68c01f8459d4377e5e98761828a5d8607295b55'
    body=['']+f.decode().splitlines()
    src=['']+subprocess.check_output(['git','-C',n,'show',REV+':'+FILE]).decode().splitlines()
    with (p/'sources/cloud/chapters-005.csv').open(encoding='utf-8-sig',newline='') as g:
        chapters={int(r['章序']):r for r in csv.DictReader(g) if r['编号']=='S0739'}
    result=[['编号','方式','署名行','发文时间','北朝行','北朝首位','北朝行SHA256','005行','005行SHA256','判断','地址']]
    def add(kind,a,i,key,why,j=0):
        m=re.fullmatch(r'晚到的约瑟 于 ([-0-9: ]+) 发表了：',src[a])
        assert m and not any(x.startswith('---------') or '发表了：' in x for x in src[a+1:i+1])
        assert not src[i].startswith('>') and src[i].count(key)==1
        pos=src[i].index(key)+1
        result.append(list(map(str,['S0739',kind,a,m[1],i,pos,sha(src[i]),j or '',sha(body[j]) if j else '',why,LINK+str(a)+'-L'+str(i)])))
    for part,source,j,label in [
        (6,130,353,'前交代旧烟壳流失'),(6,130,365,'查看破损，已写纸受损'),
        (6,130,367,'刘元老反应，北朝本无另述铝箔受损句'),(6,130,369,'次日再翻找'),
        (7,136,375,'拾荒现场遇钱六石'),(7,136,425,'问及刘汤姆的喜好'),
        (8,142,471,'包烟纸与气爆鸡两条线合流')]:
        t=chapters[part]
        data=(d/f'分章/{part:03}.txt').read_bytes()
        assert sha(data)==t['SHA256'] and t['来源']==LINK+str(source)
        assert data.decode().splitlines()[j-int(t['存本起行'])]==body[j]
        add('叙事',source-2,source,body[j],label,j)
    for a,i,key,label in [
        (588,596,'银箔','考虑过银箔，解释保留两项情节的用意'),
        (588,598,'铝箔','解释旧时空材料取舍，亦有后卷预告'),
        (1050,1058,'刘汤姆','点明刘汤姆、收集烟壳及气爆鸡供应的联系'),
        (2292,2300,'铜箔','答复替代材料问题'),
        (2292,2304,'铝箔','指向本帖较早讨论')]:
        add('作者回帖',a,i,key,label)
    assert all(key in src[596] and key in body[471] for key in ('包烟纸','气爆鸡'))
    assert all(key in src[1058] for key in ('刘汤姆','烟壳','气爆鸡'))
    doc=json.loads((v/'cloud/143/lamp-143.json').read_text(encoding='utf-8-sig'))
    w=doc['第六章异文行']
    assert doc['修订']==21219 and sha(w)==doc['核对段']['684']=='696c636fd17029d6870a61711686133a72a7edae7d4621a867258260d89c9c15'
    delta='这些单元里的铝箔也被外力损坏了。'
    assert w[5:5+len(delta)]==delta and delta not in src[130]
    assert body[367][:5]==w[:5] and body[367].split('“')[-1]==w.split('“')[-1]
    assert body[139][1:3]==body[269][2:4]=='**'
    return result
if __name__=='__main__':
    result=verify(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('lamp-notes-201.csv').open(encoding='utf-8-sig',newline='') as f:
        assert result==list(csv.reader(f))
    print('S0739 北朝三章七段、三次作者回帖五段、灰机第684行异文核合')
