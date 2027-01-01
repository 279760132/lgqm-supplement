"""S0289。参数为私存根、补遗库根。只取校读涉及的段落，不生成整书或单独读本。"""
import csv,hashlib,sys
from pathlib import Path
def h(b):return hashlib.sha256(b).hexdigest()
def pick(file):return [r for r in csv.DictReader(file.open(encoding='utf-8-sig')) if r['编号']=='S0289']
# 单独复核。位置按013校读稿从1起计。仅前三条有试校，余项保留原文。
tests={
 1259:(56,'不会不会','不会','叙述中相邻同词重复，试校留一组'),
 2403:(37,'，，','，','自白信内连用两逗，试校留一个'),
 2499:(33,'的的','的','题字前两个结构助词，试校留一个'),
 1433:(26,'什么什么','','惊讶时反问，保留口语重复'),
 1771:(32,'的的','','前一字指所抓对象，后一字组成假设语气，保留'),
 2407:(231,'我只是感叹','','原段至此，是否缺文待核，不强接下一段'),
 2409:(117,'负责','','与前后语义不合，未获同稿异字，照存')}
def build(pri,pub):
    pri,pub=Path(pri),Path(pub)
    src=pri/'cloud/013/S0289'
    before=(src/'00 存本.txt').read_bytes()
    cur=(src/'02 整理正文.txt').read_bytes()
    assert h(before)=='b785a55685d8faae5e4c8b0b8067e1b620850cb37700a350b71a28c57570cdf4'
    assert h(cur)=='ad0f61167e2fc9d532320b85baf14191c265f62ac73837c83ade1de91ad6eecd'
    a=[b'']+before.splitlines()
    b=[b'']+cur.splitlines()
    chapters=pick(pub/'sources/cloud/chapters-013.csv')
    parts=[r for r in pick(pub/'sources/collection-9-parts.csv')if r['分区']=='正文']
    assert len(chapters)==len(parts)==30
    assert '信纸' in b[2381].decode() and '张首长'in b[2383].decode()
    assert '陈洛' in b[2411].decode() and '王季明'in b[2473].decode()
    assert '自白书' in a[2473].decode()
    assert not any(b[2384:2411:2])
    assert b[2407].decode().endswith('我只是感叹') and b[2409].decode().startswith('首长')
    assert (int(chapters[27]['止行']),int(chapters[28]['起行']))==(2395,2397)
    out=['编号 013行 分类 分件 题名 发文号 楼层 分件行 首位 原字 试校 说明 013原行SHA256 试校行SHA256 来源'.split()]
    trial={}
    letter=set(range(2383,2410,2))
    for i in sorted(letter|set(tests)|{2379,2381,2411,2473}):
        rec,=[r for r in chapters if int(r['起行'])<=i<=int(r['止行'])]
        n=int(rec['顺序'])
        entry=parts[n-1]
        chapter=(src/'分章'/f'{n:03}.txt').read_bytes()
        assert h(chapter)==rec['整理SHA256']
        phys=i-int(rec['起行'])+1
        assert b[i]==chapter.splitlines()[phys-1]
        assert entry['发文号']==rec['发文号或分区']
        if i in letter or i in tests:assert a[i]==b[i]
        kind='自白信正文' if i in letter else '信件边界或署名' if i in [2379,2381,2411,2473] else '重字判断'
        pos,old,new,reason=tests.get(i,('','','','原序保留'))
        t=b[i].decode()
        revised=''
        if old:assert t[pos-1:pos-1+len(old)]==old
        if new:
            u=t[:pos-1]+new+t[pos-1+len(old):]
            assert u[:pos-1]+old+u[pos-1+len(new):]==t
            trial[i]=(t,u)
            revised=h(u.encode())
        out.append(list(map(str,['S0289',i,kind,n,rec['题名'],entry['发文号'],entry['楼层'],phys,pos,old,new,reason,h(b[i]),revised,rec['来源']])))
    assert len(letter)==14 and len(trial)==3
    return trial,out
if __name__=='__main__':
    trial,out=build(*sys.argv[1:])
    table=Path(__file__).with_name('confession-109.csv')
    assert list(csv.reader(table.open(encoding='utf-8-sig')))==out
    print('S0289 王季明自白信14段，三处另列试校，保留013选本。')
