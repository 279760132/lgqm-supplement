"""离线核验 S0585。参数为私存根目录、补遗根目录；只在内存中试校。"""
import csv, hashlib, sys
from pathlib import Path
if not __debug__:
    raise SystemExit('请启用断言')

def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()

def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def verify(v, p):
    c = v / 'cloud/012/S0585'
    raw = (c/'02 整理正文.txt').read_bytes()
    assert sha(raw) == '80621c14ade0fd3ad6ba8150be6281f21e8e6b391f1ecf84c64e23c094a70fe0'
    body = raw.decode().splitlines(keepends=True)
    tab = {int(r['顺序']): r for r in rows(p/'sources/cloud/chapters-012.csv') if r['编号']=='S0585'}
    src = {int(r['顺序']): r for r in rows(p/'sources/collection-5-parts.csv') if r['编号']=='S0585' and r['分区']=='正文'}
    assert set(src) == set(tab) == set(range(1,9))
    data = {}
    for n,t in tab.items():
        orig, = v.glob(f'library/*官坛五辑/分书/S0585 */分件/{n:03} *.txt')
        a, b = orig.read_bytes(), (c/f'分章/{n:03}.txt').read_bytes()
        assert sha(a) == t['原分件SHA256'] == src[n]['分件 SHA-256']
        assert sha(b) == t['整理SHA256']
        assert t['发文号或分区'] == src[n]['发文号'] and t['来源'] == src[n]['阅读地址']
        assert b.decode().splitlines() == [l.rstrip('\r\n') for l in body[int(t['起行'])-1:int(t['止行'])]]
        data[n] = a.decode().splitlines()
    assert [(i,j) for i,l in enumerate(body,1) for j,ch in enumerate(l,1) if ch=='*'] == [(33,106),(51,487),(65,294)]
    points = [
        (1,1,1010,1012,'删除','首节提示，未据此推断删文长度'),
        (3,33,106,106,'*','争斗，未解'),
        (3,37,74,74,'杜子腾','同一调查者'),
        (3,37,79,79,'货物清单','核看物资'),
        (3,37,136,136,'根本不像是鼠疫','对疫区物资提出质疑'),
        (4,51,419,419,'杜子腾','调查者对应'),
        (4,51,487,487,'*本没有鼠疫','仅试校此星为根，原发文无明字'),
        (5,65,294,294,'*','验伤，未解'),
        (5,65,725,725,'根本没有','同篇四字搭配，非同句异本'),
        (6,81,59,59,'根本','另见同一副词'),
        (8,179,246,246,'根本','另见同一副词')]
    out = [['编号','节','发文号','原件行','原件位','底稿行','底稿位','核验长度','定位依据','原件行SHA256','底稿行SHA256','来源']]
    for n,i,j,k,key,why in points:
        r = tab[n]
        q = i-int(r['起行'])+1
        old = data[n][q-1]
        line = body[i-1].rstrip('\r\n')
        assert old.startswith(key,k-1) and line.startswith(key,j-1)
        out.append(list(map(str,['S0585',n,r['发文号或分区'],q,k,i,j,len(key),why,sha(old),sha(line),r['来源']])))
    trial = body.copy()
    trial[50] = trial[50][:486] + '根' + trial[50][487:]
    assert trial[50][486:490] == body[64][724:728] == '根本没有'
    assert sha(''.join(trial)) == '2fa8729202bf0f998164dc3845062c7fa5c743f032ce07e059d3b5bdd1be2efa'
    trial[50] = trial[50][:486] + '*' + trial[50][487:]
    assert ''.join(trial).encode() == raw
    return out

if __name__ == '__main__':
    table = verify(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('cebu-198.csv').open(encoding='utf-8-sig',newline='') as f:
        assert table == list(csv.reader(f))
    print('S0585 八节、11处定位、1处试校及回退核验通过')
