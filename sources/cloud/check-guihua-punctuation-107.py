"""依次传私存和原书库根目录。读取107初校，核对复校标点，不回写原件。"""
import csv,re,runpy,sys
from pathlib import Path
base=runpy.run_path(str(Path(__file__).with_name('check-guihua-107.py')))
def build(pri,wiki):
    full,ch,ann,parts=base['build'](pri,wiki)
    a=full.decode().splitlines()
    orig=list(a)
    old=base['subprocess'].check_output(['git','-C',str(wiki),'show',base['REV']+':data/wikitext/'+base['TITLE']+'.txt']).splitlines()
    edits=['编号 107稿行 历史正文行 旧页行 字位 原符 校后 依据 原行SHA256 校后行SHA256 来源'.split()]
    for i,t in enumerate(a,1):
        if not t:continue
        fixes=[]
        if i in (179,559,747):
            why={179:'下段切换到李永薰的反应',559:'下段转夫人听后反应',747:'下段转众人默哀，随后重新开引'}[i]
            assert t[-1] in '！。？' and t.count('“')==1 and '”' not in t
            fixes.append((len(t)+1,'','”',why))
        elif i==933:
            assert t.endswith('"')
            fixes.append((len(t),'"','”','话末半角引号与第29位开引配对'))
        else:
            depth=0
            for pos,c in enumerate(t,1):
                if c=='“':
                    depth+=1
                    if depth==2:fixes.append((pos,c,'‘','对话内引，外层保留双引'))
                elif c=='”':
                    if depth==2:fixes.append((pos,c,'’','对话内引，外层保留双引'))
                    depth-=1
            assert depth==0
        if not fixes:continue
        rec,=[r for r in parts if r[1]=='正文' and int(r[9])<=i<=int(r[10])]
        src=int(rec[5])+i-int(rec[9])
        ids=[j for j in range(int(rec[7]),int(rec[8])+1)if base['clean'](old[j-1])]
        ref=ids[(i-int(rec[9]))//2]
        assert base['clean'](old[ref-1]).decode()==t
        for j,c,d,why in fixes:
            assert t[j-1:j-1+len(c)]==c
            t=t[:j-1]+d+t[j-1+len(c):]
        a[i-1]=t
        for j,c,d,why in fixes:
            edits.append(list(map(str,['2318',i,src,ref,j,c,d,why,base['sha'](orig[i-1].encode()),base['sha'](t.encode()),base['link'](ref,ref)])))
    assert len(edits)==21 and len({r[1]for r in edits[1:]})==12
    for t in a:
        stack=[]
        for c in t:
            if c in '“‘':
                assert c==('‘' if stack else '“') or (not stack and c=='‘')
                stack.append(c)
            elif c in '”’':
                assert stack.pop()=={'”':'“','’':'‘'}[c]
        assert not stack
    clean=('\n'.join(a)+'\n').encode()
    def unquote(t):return re.sub('[“”‘’"]','',t)
    assert unquote(clean.decode())==unquote(full.decode())
    new=[]
    for r in parts:
        if r[1]!='正文':continue
        b=('\n'.join(a[int(r[9])-1:int(r[10])])+'\n').encode()
        new.append((r[3],b))
    assert b'\n'.join(b for name,b in new)==clean
    return clean,new,ann,edits
if __name__=='__main__':
    full,ch,ann,rows=build(*sys.argv[1:3])
    file=Path(__file__).with_name('guihua-punctuation-107.csv')
    assert list(csv.reader(file.open(encoding='utf-8-sig')))==rows
    print(base['size'](full),base['sha'](full),len(rows)-1,'处标点')
