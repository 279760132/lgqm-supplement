"""python3 check-nodes-293.py 补遗根 原书库根。只在内存中恢复六个历史节点的排版以核对指纹。"""
import csv
import hashlib
import io
from pathlib import Path
import subprocess
import sys

BASE='67a745ea62e5381b8af2e1187ba356fea9fec21a'
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
SHA=lambda s:hashlib.sha256(s if isinstance(s,bytes)else s.encode()).hexdigest()

def get(repo,commit,file):
    return subprocess.check_output(['git','-C',str(repo),'show',commit+':'+file])

def paragraphs(rows,n,breaks=(),empty=(),italics=(),spaces=()):
    it=iter(rows)
    page=[]
    for i in range(1,n+1):
        if i in breaks:
            page.append('<p class="ztext-empty-paragraph"><br/></p>')
            continue
        s='' if i in empty else next(it)
        if i in spaces:s=' '+s
        if i in italics:s='<i>'+s+'</i>'
        page.append('<p>'+s+'</p>')
    assert next(it,None)is None
    return ''.join(page)

def verify(p,o):
    if not __debug__:raise SystemExit('请启用断言')
    def read(path):
        return list(csv.DictReader(io.StringIO(get(p,BASE,path).decode('utf-8-sig'))))
    art={int(r['文章号']):r for r in read('sources/cloud/yang-articles-290.csv')if r['回执序号']=='5' and r['旧号对照']}
    assert set(art)=={38474071,38474288,43839157,82342928,82365944,82579736}
    jobs={int(r['编号']):r for r in read('production/list.csv')if r['编号']in ['2573','2577','2586']}
    ready={r['编号']:r for r in read('sources/cloud/ready.csv')}
    books={}
    for k,j in jobs.items():
        assert j['可开始制作']=='是' and all(j[x]=='未见'for x in ['已生成音频','已制成视频','已上传B站'])
        f='sources/cloud/text/%s/'%k
        body=get(p,BASE,f+'manuscript.txt')
        assert SHA(body)==ready[str(k)]['存本SHA256']and SHA(body)[:12]==j['版本指纹']
        assert body==b''.join(get(p,BASE,f+'chapters/%03d.txt'%n)for n in range(1,{2573:11,2577:2,2586:4}[k]))
        books[k]=['']+body.decode().splitlines()
    out=[['编号','文章号','选本起行','选本止行','选本非空段','选本文字字符含段内空格','原节点字符含标签','选本去空段连接SHA256','恢复原节点SHA256','核对结论']]
    pos=[['编号','文章号','原节点p序','选本行或行间','行内位','原件形态','现选本处理','选本所在行SHA256']]
    def check(k,i,a,b,html,note):
        values=books[k][a:b+1:2]
        assert all(values)and not any(books[k][a+1:b:2])
        d=art[i]
        assert d['旧号对照']==str(k) and d['站内转载字段']=='need_review'
        assert len(html)==int(d['原文节点含标签字符'])and SHA(html)==d['原文节点SHA256'],i
        out.append([k,i,a,b,len(values),len(''.join(values)),len(html),SHA(''.join(values)),SHA(html),note])
    s=books[2573]
    assert s[497]=='第八章 荒唐' and s[543]=='第九章 大结局' and s[697]=='完'
    node=paragraphs(['#明天大结局']+s[497:542:2],33,[2,4,5,6,9,14,18],[32,33])
    check(2573,38474071,497,541,node,'题前预告另记，23段与选本一致')
    pos.append([2573,38474071,1,'497前','','末篇发布预告','保留为题外说明',''])
    b=s[543:698:2]
    for n in [653,655,657,659]:
        assert s[n].startswith('“')and s[n].endswith('。”')
        j=(n-543)//2
        b[j]=b[j][:-1]
    node=paragraphs(b,110,[4,6,12,19,20,28,29,33,42,43,46,51,58,59,68,70,74,80,82,84,85,86,88,89,96,97,106,107],[1,2,109,110],[31,32],[98])
    check(2573,38474288,543,697,node,'结局与返场78段，选本4处补闭引，逐字核回')
    for n in [653,655,657,659]:
        segment='<p>'+s[n][:-1]+'</p>'
        assert node.count(segment)==1
        i=node[:node.index(segment)].count('</p>')+1
        pos.append([2573,38474288,i,n,len(s[n]),'句号后无闭引','保留选本编辑闭引',SHA(s[n])])
    s=books[2577]
    old=get(o,WIKI,'data/wikitext/澳宋小误会——我选吴南海.txt').decode().splitlines()[109]
    assert old.count('?')==4 and old.replace('?','·')==s[65]
    vals=[]
    for n in range(1,168,2):
        if n in [53,71]:
            vals.append('-'*19)
            pos.append([2577,43839157,28 if n==53 else 39,f'{n-2}至{n}','','19枚半角短横','原位分场，保留段间空行',''])
        vals.append(s[n].replace('·','•')if n==65 else s[n])
    node=paragraphs(vals,88,[27,38],italics=[88])
    assert node.split('</p>')[34]=='<p>'+s[65].replace('·','•')
    check(2577,43839157,1,167,node,'84段，4处分隔符字形对应，另有2条分场线')
    for m in [59,66,141,145]:
        assert old[m-1]=='?'and s[65][m-1]=='·'
        pos.append([2577,43839157,35,65,m,'知乎U+2022，旧页110为U+003F','选本U+00B7作人名间隔',SHA(s[65])])
    s=books[2586]
    title=jobs[2586]['作品']
    assert s[1]=='第一章 夜审'and s[105]=='第二章 逢迎'and s[167]=='第三章 终局'and s[317]=='（完）'
    one=paragraphs(s[1:104:2],52,spaces=[22])
    check(2586,82342928,1,103,one,'第一章52段同文')
    link='<p></p><a href="https://zhuanlan.zhihu.com/p/82342928" data-draft-node="block" data-draft-type="link-card" class="internal">潘建龙：'+title+'</a><p>前情↑</p>'
    two=paragraphs(s[105:166:2],31)
    check(2586,82365944,105,165,link+two,'去前情链接和指示，第二章31段同文')
    pos.append([2586,82365944,2,'105前','','原第一章链接及前情提示','第二章正文从第3个p起',''])
    full=paragraphs([title]+s[1:318:2],160,spaces=[23,132])
    assert full.startswith('<p>'+title+'</p>'+one+two)
    check(2586,82579736,1,317,full,'去总题后三章159段同文，前83段覆盖两次单发')
    pos.append([2586,82579736,85,167,1,'第三章题头','全本比两次单发续出76段至完',SHA(s[167])])
    return {'nodes-293.csv':out,'node-places-293.csv':pos}

if __name__=='__main__':
    for file,result in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(file).open(encoding='utf-8-sig',newline='')as f:
            assert [list(map(str,r))for r in result]==list(csv.reader(f))
    print('三部公开选本及14件分章、六个来源节点逐字节指纹与13处差异定位通过。')
