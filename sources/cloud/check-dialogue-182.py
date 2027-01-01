"""按相对位置核对两次问答。参数依次为私存、北朝库、旧书库。"""
import csv,hashlib,re,subprocess,sys
from pathlib import Path
if not __debug__: raise SystemExit('请启用断言')
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
O='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def sha(x):
    return hashlib.sha256(x.encode() if isinstance(x,str) else x).hexdigest()
def git(p,s):
    return ['']+subprocess.check_output(['git','-C',str(p),'show',s]).decode().splitlines()
def straight(x):
    return re.sub('[“”"]','"',x.strip())
def verify(v,n,o):
    t=git(n,N+':content/beichao/671638.md')
    old=git(o,O+':data/wikitext/新任的文宣相秦元老.txt')
    main=(v/'cloud/080/2460-25/02 整理正文.txt').read_bytes()
    more=(v/'cloud/082/2460-30/02 整理正文.txt').read_bytes()
    assert sha(main)=='3bfe4e0853e8dee965046cd84d9ca16aa35c41804d5fefffd08ba7acd426d960'
    assert sha(more).startswith('c7e7d69f0e32')
    s=['']+main.decode().splitlines()
    assert [(i,l.index('?')+1)for i,l in enumerate(s)if '?' in l]==[(241,84),(565,219)]
    out=[['编号','选本行','起位','标记','判断','北朝671638行','原书库行','选本行SHA256','北朝行SHA256','原书库行SHA256']]
    def add(k,i,l,w,z,b=0,c=0):
        assert l.count(w)==1
        out.append([k,str(i),str(l.index(w)+1),w,z,str(b or ''),str(c or ''),sha(l),sha(t[b])if b else '',sha(old[c])if c else ''])
    for j,x in [(155,s[155]),(1822,t[1822]),(1656,old[1656])]:
        assert '拔出了几座后' in x and '王瑞相' in x and '大沽口' in x
    assert s[155][138:141]=='几座后'
    add('2460-25',155,s[155],'几座后','量词后无对象，未获异文，不据问号结论推补',1822,1656)
    assert straight(t[1928])==straight(s[241])
    assert straight(t[2324])==straight(s[565])==straight(old[2079])
    assert s[241][68:70]=='问道' and s[241][80:84]=='是谁啊?' and s[241][116:118]=='？”'
    assert s[241][119:124]=='李师爷说道' and s[241][182:184]=='潞王'
    assert s[565][215:219]=='如何啊?' and s[565][220]=='”' and s[565][222:227]=='李孝鹏说道'
    assert s[565][266:268]=='生意' and s[565][311]=='？'
    assert not any('郡主是谁啊' in l for l in old[1689:1754])
    add('2460-25',241,s[241],'?','疑问代词后，段内117位全角问号，120位李师爷作答',1928)
    add('2460-25',565,s[565],'?','询问生意，221位闭引，223位李孝鹏答，312位全角问号',2324,2079)
    a=['']+more.decode().splitlines()
    for i,h,w,comment in [(201,2318,'吗?','同段再用全角问号'),(257,2374,'吗?','闭引后接秦瑞雨答话'),(515,2633,'了?','同段再用全角问号'),(517,2635,'主?','闭引后接冷凝云答话')]:
        assert w in a[i] and w in old[h] and a[i].index('?')==old[h].index('?')
        right=a[i].split('?',1)[1]
        if i in (201,515):assert '？' in right
        if i==257:assert '秦瑞雨说道' in right[:10]
        if i==517:assert '冷凝云说道' in right[:10]
        add('2460-30',i,a[i],'?',comment,c=h)
    return out
if __name__=='__main__':
    rows=verify(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('dialogue-182.csv').open(encoding='utf-8-sig')as f:
        assert rows==list(csv.reader(f))
    print('2460-25 OK',len(rows)-1)
