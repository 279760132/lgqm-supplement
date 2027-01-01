"""python3 check-inline-303.py 私存根 补遗根 原书库根。只读，校读试样仅在内存中还原。"""
import csv,hashlib,io,re,subprocess,sys
from pathlib import Path
BASE='836a2d7f53af8aa19758a56172605a2314c526d4'
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PAIR=re.compile(r'(?:[\u4e00-\u9fff][a-z]{2,8}){2,}')
DUP=[(35,2,'是','三次应声，有逗号断开'),(115,39,'的','定语后单用一字可通'),(131,2,'是','应答后另起保证'),(187,23,'是','否定复说后接判断句'),(379,10,'的','那么的后接形容词'),(479,8,'有','还有与有人两种切分可通'),(789,18,'他','主语及后续口语可能相邻'),(815,52,'的','样子前连续两个助词'),(919,9,'是','一定后接全部人，无应答分隔')]
REF={3:(55,45),35:(71,77),67:(88,109),103:(107,145),115:(113,157),131:(122,175),187:(154,237),255:(194,315),261:(198,321),379:(267,453),479:(326,565),789:(578,0),815:(606,0),919:(684,0)}
def hs(t):
    return hashlib.sha256(t if isinstance(t,bytes)else t.encode()).hexdigest()
def git(repo,rev,path):
    return subprocess.check_output(['git','-C',str(repo),'show',rev+':'+path]).decode('utf-8-sig')
def read(f):
    with f.open(encoding='utf-8-sig',newline='')as fp:return list(csv.DictReader(fp))
def verify(v,p,o):
    if not __debug__:raise SystemExit('请启用断言')
    jobs={r['编号']:r for r in csv.DictReader(io.StringIO(git(p,BASE,'production/list.csv')))}
    c=p/'sources/cloud'
    books={}
    for k,b,fp,status in [('2159','123','9da8f3120faeae2922ad17ff4ea55954fb2ff1cc17d764cf457cbdf8d1286f22','待核'),('S0469','122','9e248c917e64855bfb80831ee6e9f8244e2e6cf6e2c55f824dc7b08549dd42c1','否')]:
        assert jobs[k]['可开始制作']==status and jobs[k]['版本指纹']==fp[:12]
        assert all(jobs[k][x]=='未见'for x in ['已生成音频','已制成视频','已上传B站'])
        home=v/'cloud'/b/k
        whole=(home/'02 整理正文.txt').read_bytes()
        assert hs(whole)==fp
        books[k]=['']+whole.decode().splitlines()
        parts=[r for r in read(c/f'chapters-{b}.csv')if r['编号']==k]
        assert len(parts)==(23 if k=='2159'else 10)
        for r in parts:
            body=(home/'分章'/('%03d.txt'%int(r['顺序']))).read_bytes()
            assert hs(body)==r['SHA256']
    s=books['2159']
    f=v/'cloud/123/2159'
    buf=(f/'对照/灰机.json').read_bytes()
    assert hs(buf)=='a988e8a0dceb202ca4951e35d4db7cf9a6bba713429fc4b22f6160db06ee0e70'
    import json
    h=['']+json.loads(buf)['选行']
    w=['']+git(o,WIKI,'data/wikitext/伏波军特化联的黎明.txt').splitlines()
    for n,(i,j) in REF.items():
        assert ''.join(s[n].split())==''.join(h[i].split())
        if j:assert ''.join(s[n].split())==''.join(w[j].split())
    d=['']+(v/'cloud/122/S0469/原页/题署与存文.txt').read_text().splitlines()
    assert '接上篇《伏波军特化联的黎明》'in d[15]and d[44]==books['S0469'][23]
    forum=read(c/'petn-123.csv')
    def pid(n):
        rec,=[r for r in forum if int(r['官坛起行'])<=n<=int(r['官坛止行'])]
        return rec['发文号']
    layout=[['编号','选本行','首位','止位','官坛发文号','原书库行','对照本','对照行','汉字层','拼音层按组','右邻汉字','选本行SHA256']]
    for k,lines in books.items():
        for n,l in enumerate(lines):
            for m in PAIR.finditer(l):
                tokens=re.findall(r'([\u4e00-\u9fff])([a-z]+)',m.group())
                cn=''.join(q for q,_ in tokens);lat=' '.join(q for _,q in tokens)
                assert ''.join(a+b for a,b in zip(cn,lat.split()))==m.group()
                if k=='2159':i,j=REF[n];source='修订28085选行'
                else:i,j,source=44,'','修订30567题署与存文'
                layout.append([k,n,m.start()+1,m.end(),pid(n)if k=='2159'else '',j,source,i,cn,lat,l[m.end()],hs(l)])
    assert [r[8]for r in layout[1:]]==['常在战场的指导意','开心','爱的教育','友好交流','得力助手']
    assert layout[1][10]=='见'and '你ta娘'in s[261]
    assert '****' in s[255] and pid(255)=='532217310'
    text=(f/'02 整理正文.txt').read_bytes().decode()
    trial=[['编号','选本行','重字首位','原字','发文号','修订28085选行','原书库行','判断','处理','原行SHA256','试校行SHA256','独立试校全文SHA256','还原SHA256']]
    for n,j,ch,why in DUP:
        assert s[n][j-1:j+1]==ch*2
        test=n in [115,379,815,919]
        row=['2159',n,j,ch*2,pid(n),REF[n][0],REF[n][1]or'',why,'仅试略后一字'if test else '保留',hs(s[n])]
        if test:
            off=sum(map(len,text.splitlines(keepends=True)[:n-1]))+j
            t=text[:off]+text[off+1:]
            assert t[:off]+ch+t[off:]==text
            row.extend([hs(t.splitlines()[n-1]),hs(t),hs(text)])
        else:row.extend(['','',''])
        trial.append(row)
    return {'inline-303.csv':layout,'inline-trials-303.csv':trial}
if __name__=='__main__':
    for name,rows in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name).open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows]
    print('2159和S0469两套存本、五处汉拼交错、九处相邻字与四个单处试样还原通过。')
