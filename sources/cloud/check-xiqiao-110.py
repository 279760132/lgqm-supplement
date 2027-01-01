"""S0378。参数为私存根、补遗库根，可加新私稿目录。只读，不请求原帖。"""
import csv,hashlib,re,sys
from pathlib import Path
from collections import Counter
K='S0378'
SRC='7c965eccd843c5d35a19da172620447d6f7b83898ce78eaaa17a6e431ca3b2fc'
def h(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(re.sub(r'\s','',b.decode()))
def pick(path):return [r for r in csv.DictReader(path.open(encoding='utf-8-sig'))if r['编号']==K]
def build(pri,pub):
    d=Path(pri)/'cloud/015'/K
    book,=(Path(pri)/'library').glob('*/分书/S0378 *')
    c=Path(pub)/'sources/cloud'
    src=(d/'02 整理正文.txt').read_bytes()
    assert h(src)==SRC and (d/'00 存本.txt').read_bytes()==src
    lines=['']+src.decode().splitlines()
    assert len(lines)==324
    ch015=pick(c/'chapters-015.csv')
    source=pick(c.parent/'continued-parts.csv')
    forum=[r for r in source if r['分区']=='正文']
    assert len(forum)==len(ch015)==5
    old={}
    for j,(entry,chapter)in enumerate(zip(forum,ch015),1):
        p,=(book/'分件').glob(f'{j:03} *.txt')
        raw=p.read_bytes()
        b=(d/'分章'/f'{j:03}.txt').read_bytes()
        assert h(raw)==entry['整理后 SHA256']==chapter['原分件SHA256']
        assert h(b)==chapter['SHA256'] and b==raw+(b'\n' if j!=5 else b'')
        lo=int(chapter['起行'])
        for off,t in enumerate(raw.decode().splitlines(),1):
            assert lines[lo+off-1]==t
            if t:old[lo+off-1]=(j,off)
    assert lines[95]=='备注：' and 'V剪' in lines[75] and '菊花剪' in lines[83]
    assert lines[97].startswith('雪茄V剪') and lines[97].endswith('图片为附录1')
    assert '菊花剪' in lines[99] and lines[99].endswith('图片附录2')
    assert lines[101].startswith('雪茄风味参考') and '雪茄剪'in lines[105]
    assert lines[197].startswith('（设定：') and lines[321].endswith('有没有）。')
    assert lines[323].endswith('这个短文就完结了。')
    ann=[]
    for i,r in enumerate(pick(c/'annex-015.csv'),1):
        b=(d/'附录'/f'{i:03}.txt').read_bytes()
        assert h(b)==r['SHA256']
        ann.append((r['分件名'],b))
    assert len(ann)==3
    edits={}
    def move(i,x,y,seq,why):
        assert i not in edits and 1<=x<=y<=len(lines[i])
        edits[i]=(x,y,'',seq,why)
        return lines[i][x-1:y]
    def add(title,t):ann.append((title,(t+'\n').encode()))
    add('夜猫子一团致敬说明',move(41,6,40,4,'配方名保留，致敬说明单列'))
    refs=[]
    for n,(i,x) in enumerate([(75,39),(83,34),(91,155)],1):
        mark=move(i,x,x+4,5,'正文注号移至对应备注前')
        assert mark==f'（备注{n}）'
        refs.append(mark)
    memo=move(95,1,3,5,'备注分题')
    for index,i in enumerate([97,99,101]):
        detail=move(i,1,len(lines[i]),5,'两件工具说明及风味参考')
        memo+='\n\n'+refs[index]+detail
    add('雪茄剪与风味三注',memo)
    add('服务人员设定',move(197,1,len(lines[197]),6,'原标设定，人物动机旁注，回接195与199之间'))
    add('海岛冰茶配方说明',move(263,1,len(lines[263]),7,'面向读者的说明，原配方仍在'))
    add('半岛咖啡配方说明',move(267,1,len(lines[267]),8,'改版缘起，原配方仍在'))
    add('学校设定旁注',move(321,341,355,9,'仅移出作者对设定存疑的括注'))
    add('篇末完结说明',move(323,38,46,10,'收尾情节仍在，作者完结说明移附录'))
    assert lines[185][0]=='”' and lines[185][16:18]=='？“'
    edits[185]=(1,18,'“'+lines[185][1:17]+'”',0,'纠正第1及18位倒置双引号，问句后接叙述')
    assert len(ann)==10
    out=['编号 分件 发文号 楼层 分件原行 015稿行 原首位 原末位 110稿行 另列附录 处置 原行SHA256 校后行SHA256 来源'.split()]
    body=[];ch=[];newid={}
    for j,r in enumerate(ch015,1):
        part=[]
        for i in range(int(r['起行']),int(r['止行'])+1,2):
            s=lines[i]
            t=s
            if i in edits:
                x,y,ins,seq,why=edits[i]
                t=s[:x-1]+ins+s[y:]
            if t:
                assert re.sub('“[^“”]*”','',t).count('“')==0 and re.sub('“[^“”]*”','',t).count('”')==0
                newid[i]=len(body)*2+1
                part.append(t);body.append(t)
            if i in edits or i in [93,105,195,199,317]:
                if i not in edits:
                    x=y=seq=''
                    why='保留疑符，未校字' if i in (195,199,317) else '失剪与归还，剧情相接'
                _,orig=old[i]
                ref=forum[j-1]
                out.append(list(map(str,[K,j,ref['发文号'],ref['楼层'],orig,i,x,y,newid.get(i,''),seq or '',why,h(s.encode()),h(t.encode()) if t else '',ref['原帖位置']])))
        ch.append((r['分件名'],('\n\n'.join(part)+('\n\n' if j<5 else '\n')).encode()))
    full=b''.join(b for _,b in ch)
    assert full==('\n\n'.join(body)+'\n').encode()
    assert Counter(src.decode().replace('\n',''))==Counter((full+b''.join(b for _,b in ann[3:])).decode().replace('\n',''))
    assert [newid[i]for i in [195,199,317]]==[187,189,303]
    assert [i for i,t in enumerate(lines)if '**'in t]==[195,199,317]
    return full,ch,ann,out
if __name__=='__main__':
    full,ch,ann,rows=build(*sys.argv[1:3])
    file=Path(__file__).with_name('xiqiao-110.csv')
    assert list(csv.reader(file.open(encoding='utf-8-sig')))==rows
    if len(sys.argv)>3:
        base=Path(sys.argv[3])
        assert (base/'02 整理正文.txt').read_bytes()==full
        for sub,parts in [('分章',ch),('附录',ann)]:
            for i,(_,data) in enumerate(parts,1):
                assert (base/sub/f'{i:03}.txt').read_bytes()==data
    print(K,size(full),h(full),len(ch),len(ann),sum(size(x) for _,x in ann[3:]))
