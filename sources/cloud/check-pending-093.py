"""复核天津议和、茶餐厅两段叙事。只记录定位，不读取缺失段。"""
import csv
import hashlib
from pathlib import Path
import subprocess
import sys
import unicodedata
import re

N = 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
W = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'


def show(repo, ref, path):
    return subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines()


def lines(path, expected):
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest()==expected
    return data.decode().splitlines()


def norm(t):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())


def verify(original,north,private=None):
    def posts(term):
        paths = subprocess.check_output(['git','-C',north,'grep','-lF','-e',term,N,'--','content/beichao/*.md'])
        return {int(Path(p).stem) for p in paths.decode().splitlines()}
    def nt(i):
        return show(north,N,'content/beichao/'+str(i)+'.md')
    person=posts('王瑞相')
    site=posts('大沽口')
    assert len(person)==55 and len(site)==27 and person & site=={19444,652460,671638}
    assert posts('拔出了几座')==posts('原地做起了买卖')=={671638}
    assert '历史上在大沽口' in nt(19444)[15553]
    idx=nt(652460)
    assert '京津·雾霾之战' in idx[1395] and '朝粉的北直隶攻略' in idx[2009]
    n=nt(671638)
    w=show(original,W,'data/wikitext/新任的文宣相秦元老.txt')
    for i in (1520,1790,1936):
        assert n[i-1].startswith('表情生动泰瑞尔 于')
    assert '广州城防' in n[1531] and '第二天' in n[1543] and '大沽口' in n[1821]
    checks=[(1532,1394,0,'拔出外围窝点'),(1544,1408,0,'拔除了窝点'),
            (1822,1656,155,'拔出了几座后'),(1830,1664,163,'天津卫开埠'),
            (1946,1753,253,'为了立威'),(2100,1909,405,'xx方'),(2270,2041,527,'被xx')]
    for j,k,_,term in checks:
        assert term in n[j-1] and term in w[k-1]
    assert n[1821][138:144]==w[1655][121:127]=='拔出了几座后'
    print('2460-25 北朝与旧页七处通过，同见人名地名三帖')
    if not private:
        return
    root=Path(private)
    q=lines(root/'cloud/080/2460-25/02 整理正文.txt','3bfe4e0853e8dee965046cd84d9ca16aa35c41804d5fefffd08ba7acd426d960')
    assert all(term in q[i-1] for _,_,i,term in checks if i)
    assert q[154][135:141]=='拔出了几座后'
    a=lines(root/'cloud/042/S0224/02 整理正文.txt','be8af1c57300b1cccca5376ad69ccb1be4df4a99a50147b5a9b16a67fed43b4f')
    lib=next((root/'library').glob('*官坛六辑'))
    with (lib/'分件行号.csv').open(encoding='utf-8-sig') as f:
        rows={int(r['次序']):r for r in csv.DictReader(f) if r['编号']=='S0224' and r['分区']=='正文'}
    for no,pid,sha,marks in [
        (28,'532552865','df2e314e3ac3b1b22152971c652bd990bdff6010677e2eb0aef9c10e9d4f7590',
         [(7,871,'三人'),(11,875,'卡座'),(15,879,'广播'),(19,881,'凌果儿'),
          (21,883,'三人'),(21,883,'卡座'),(37,899,'老冯'),(37,899,'账')]),
        (35,'532566817','cd02c30d18415221c467bf7f3d42a1866be92c76bfeed02520f5a2c1d9889a9b',
         [(19,1161,'分店'),(19,1161,'广州'),(21,1163,'老冯'),(25,1167,'老冯'),(25,1167,'凌果儿')])]:
        r=rows[no]
        assert r['来源'].endswith('#pid'+pid) and r['分件 SHA-256']==sha
        s=lines(lib/r['相对路径'],sha)
        for i,j,term in marks:
            assert term in a[j-1] and norm(a[j-1])==norm(s[i-1])
    assert a[880][49]==a[880][102]=='“' and a[880][58]==a[880][113]=='”'
    print('S0224 第28、35章与042稿九处原段定位通过')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)not in (3,4):
        raise SystemExit('python3 check-pending-093.py 原书库 北朝备份 [私存库]')
    verify(*sys.argv[1:])
