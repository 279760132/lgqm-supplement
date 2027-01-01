"""按发文及归一连续十五字定位，参数为原书库、北朝、已授权存档。仅输出位置和统计值。"""
import csv,hashlib,re,sys,subprocess,unicodedata
from pathlib import Path
root=Path(__file__).resolve().parent
def git(p,ref):
    return subprocess.check_output(['git','-C',p,'show',ref]).decode('utf-8-sig').splitlines()
def digest(lines):
    return hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()
def norm(t):
    return ''.join(x for x in unicodedata.normalize('NFKC',t).casefold() if x.isalnum())
wr='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def archive(v,k):
    return next(Path(v).glob('library/*续校/未完或缺文/'+k+' */02*txt')).read_text().splitlines()
def gram(a):
    index={}
    for j,t in enumerate(a,1):
        z=norm(t)
        for x in range(len(z)-14):index.setdefault(z[x:x+15],j)
    return index
def overlap(a,z):
    hits=[a.get(z[i:i+15]) for i in range(len(z)-14)]
    valid=[j for j in hits if j]
    return [len(valid),min(valid) if valid else '',max(valid) if valid else '']
def calc(orig,north,v):
    result=[]
    def source(n):return git(north,nr+':content/beichao/'+str(n)+'.md')
    for k,title,n,author,spans in [('2133','临高虎狼',6834,'深海鱼类',[(458,496),(644,690),(724,894),(974,1154)]),('2860','风云初记',601866,'plhsj',[(640,724),(726,808),(810,868),(978,982),(1002,1006),(1014,1100),(1116,1120),(1164,1228),(1230,1234),(1236,1240)])]:
        a=archive(v,k)
        w=git(orig,wr+':data/wikitext/'+title+'.txt')
        t=source(n)
        if k=='2133':
            assert [i for i in range(677,720,2) if norm(w[i-1])!=norm(w[i-1+44])]==[685]
            assert all(norm(w[720+i])==norm(a[570+i]) for i in range(0,43,2))
        else:
            assert a[1178].startswith('十五') and a[1266]=='转正'
            assert all(a[j-1].startswith('*第七卷')for j in [1271,1273,1275])
        for p,q in spans:
            assert t[p-1].startswith(author+' 于 ')
            lines=t[p-1:q]
            z=norm(''.join(x for x in lines[1:] if not x.startswith(('>','本帖最后由','---'))))
            result.append([k,n,p,q,author,digest(lines),len(z),*overlap(gram(w),z),*overlap(gram(a),z),f'https://github.com/lzjluzijie/beichao/blob/{nr}/content/beichao/{n}.md#L{p}-L{q}'])
    t=source(613300)
    assert '4105734368' in t[1553] and '4108975072' in t[1561] and all('zltts1' in t[i] for i in (1553,1561))
    return result
if __name__=='__main__':
    with (root/'lineage-097.csv').open(encoding='utf-8-sig') as f:
        assert list(csv.reader(f))[1:]==[list(map(str,row))for row in calc(*sys.argv[1:])]
    print('两稿14段发文指纹及15字定位、2669双题录复核通过')
