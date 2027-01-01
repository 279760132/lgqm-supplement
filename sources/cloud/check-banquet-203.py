"""2294 仅验位置及指纹。参数依次为私存、补遗、北朝与旧书库根目录。"""
from pathlib import Path
import csv, hashlib, re, subprocess, sys
if not __debug__: raise SystemExit('请启用断言')

def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()

def git(p,r,f):
    return ['']+subprocess.check_output(['git','-C',p,'show',r+':'+f]).decode().splitlines()

def verify(v,p,n,o):
    b,=v.glob('library/*续校/仅可分卷或选篇/2294 */02 正文.txt')
    raw=b.read_bytes()
    assert sha(raw)=='ba4325866fd07e166ec5e3353adc32c406ff6171defdf6e7c466c49e5cbb0962'
    a=['']+raw.decode().splitlines()
    assert len(a)==116
    t=a[115]
    post=git(n,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','content/beichao/781976.md')
    old=git(o,'a4f7b3385a6ddd115abd1633f8e205a67c60076f','data/wikitext/大国重器.txt')
    with (p/'sources/cloud/boundaries-127.csv').open(encoding='utf-8-sig',newline='')as f:
        r,=[r for r in csv.DictReader(f) if r['编号']=='2294' and r['旧页行']=='202']
    assert r['快照行']=='116' and r['修订号']=='20874' and r['行SHA256']==sha(t)
    assert t==old[202]==post[28][9376:9793] and len(t)==417
    assert 'zoff 于 ' in post[148] and a[43][25:33]==post[156][69:77]
    assert t[214:220]==a[17][110:116]==a[49][20:26]
    assert t[255:257]==a[113][52:54]==a[113][55:57]
    assert t[197]=='“' and t[266]=='。' and t[300]=='？' and t[347]==t[355]=='"' and t[393]=='”'
    assert t[375:381]==t[381:387]==t[387:393] and t[380]=='！'
    assert t[394:].startswith('佐夫又') and t[404:].startswith('一头倒') and t[411:].startswith('呼呼大睡')
    zones=[
        (1,197,'叙事与对白','醉态、取烟、呛咳'),
        (198,267,'醉语','215至220回扣17、49行；256至257承113行'),
        (268,301,'古词化用','岳飞《小重山》下阕，284至285、290有异文'),
        (302,309,'待核','衔接短句，出处和起唱点未证'),
        (310,321,'古词化用并有改字','310至313及315至318对应辛弃疾《破阵子》开头两句中的片段，不能将整句等同原词'),
        (322,347,'待核','韵文与过渡语，347紧接内引，未核源'),
        (348,365,'古词对应','辛弃疾《贺新郎》篇末，348与356为半角引号'),
        (366,381,'古词对应','辛弃疾《永遇乐》下阕的一组分句'),
        (382,393,'复沓','与376至381同组六位再复两次，非重复抓取'),
        (394,394,'闭引','配198开引'),
        (395,417,'叙事','起唱叙述、倒桌、睡着')]
    out=[['编号','选本行','旧页行','修订20874行','首位','末位','北朝28行首位','北朝28行末位','字符数','区间SHA256','类型','依据']]
    end=0
    for i,j,kind,note in zones:
        assert i==end+1
        end=j
        out.append(list(map(str,['2294',115,202,116,i,j,9376+i,9376+j,j-i+1,sha(t[i-1:j]),kind,note])))
    assert end==len(t)
    return out
if __name__=='__main__':
    result=verify(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('banquet-203.csv').open(encoding='utf-8-sig',newline='')as f:
        assert result==list(csv.reader(f))
    print('2294 末行417位、11段及两处前文照应通过，保留原稿')
