"""私存、北朝库、旧书库、可选原始发帖压缩备份。核验2599，仅读取。"""
from pathlib import Path
import csv,gzip,hashlib,html,json,re,subprocess,sys
if not __debug__:raise SystemExit('请启用断言')
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
O='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
T='8014a9db5fc09b3957b2b0f187effd97bb3b636eb69b5d9b69a5be8d2c758d01'
# 发文号、发言头、正文行、直接回复目标、对读选本行、旧页行、类别、核点
facts=[
(12026898,1896,1898,0,263,279,'第六节货物清单','货物清单 一万多元 生活点卷'),
(12037237,2112,2124,0,303,319,'第七节规划面积','不会低于3个平方公里'),
(12247397,2568,2632,0,487,498,'末节倒数第二段','广东 广西'),
(12247397,2568,2634,0,489,500,'末节正文终点','动物园'),
(12247397,2568,2636,0,491,0,'作者完篇标记','全文完'),
(12247489,2676,2684,12247477,0,0,'回应完篇询问，仅表示可能补充','最多 补充'),
(12247517,2704,2716,12247510,0,0,'回应园区面积，区分当时及以后','南宝 超过了2平方公里 以后 超过4平方公里'),
(12251246,2732,2740,12250717,0,0,'回应购买和保育','灭绝 买了养'),
(12261705,2756,2764,12261043,0,0,'回应海龟问题','海龟 荷兰人'),
(12266155,2768,2776,12261043,0,0,'补答同一提问的数量限制','初期 数量限制'),
(12269511,2786,2794,12268551,0,0,'回问他人作品后续','大女儿 后续'),
(12314269,2824,2832,12313997,0,0,'答动物园总花费下限','点卷 资金 万元以上'),
(12314346,2846,2854,12314283,0,0,'补述计入元老点卷的概算','元老的点卷 五万 象鸟最贵'),
(12314478,2870,2878,12314465,0,0,'回答价格原因','欧洲人 低价买')]
def sh(t):return hashlib.sha256(t.encode() if isinstance(t,str)else t).hexdigest()
def git(p,r):return ['']+subprocess.check_output(['git','-C',str(p),'show',r]).decode().splitlines()
def raw(f):
    assert sh(f.read_bytes())==T
    with gzip.open(f,'rb')as g:
        for s in g:
            if b'762399' not in s:continue
            d=json.loads(s)
            if str(d['tid'])=='762399':
                return {int(r['pid']):r for r in d['posts']}
    raise AssertionError('没有该帖')
def verify(v,n,o,g=None):
    source=v/'cloud/011/2599/02 整理正文.txt'
    assert sh(source.read_bytes())=='bbb792073cb1891994137dc621ffa5385f31394eea8a3200553aaab198c7a59e'
    a=['']+source.read_text().splitlines()
    w=git(o,O+':data/wikitext/灭绝濒危动物的引进和保护同人.txt')
    b=git(n,N+':content/beichao/762399.md')
    assert len(a)==492 and '完结' in w[26] and '9月8日更新完结' in b[4]
    assert a[263]==w[279] and '一万多元' in a[263]
    assert a[303]==w[319] and '不会低于10个平方公里' in a[303]
    assert a[487]==w[498].strip()==b[2632].strip() and a[489]==w[500].strip()==b[2634].strip()
    assert a[491]==b[2636].strip() and '全文完' not in ''.join(w[498:])
    assert '1637年的月' in b[1898] and '1637年的月' in a[257]
    assert [i for i in range(2569,len(b))if b[i].startswith('duyiqun0203 于 ')]==[r[1]for r in facts[5:]]
    assert '一共花' in b[2808] and '最起码的' in b[2842]
    if g:
        t=raw(g)
        uid=t[12247397]['uid']
        assert [i for i,z in t.items()if i>12247397 and z['uid']==uid]==[r[0] for r in facts[5:]]
    rows=[['编号','发文号','原发时间','显示末编时间','北朝行','直接回复发文号','011选本行','旧页行','位置说明','北朝原行SHA256','011行SHA256','旧页行SHA256','北朝来源']]
    for pid,h,j,reply,i,k,role,words in facts:
        when=re.fullmatch('duyiqun0203 于 (.+) 发表了：',b[h])[1]
        edited=re.search('本帖最后由 duyiqun0203 于 (.+?) 编辑',b[h+2])
        edit=edited[1]if edited else ''
        assert all(s in b[j]for s in words.split())
        if pid==12247397:assert edit=='2018-9-24 10:53'
        if reply:assert b[j+2]=='---------' and not b[j].startswith('>')
        if g:
            post=t[pid]
            assert post['uid']==uid and post['post_time']==when
            y=post['content']
            if edit:assert edit in y
            if reply:
                assert re.findall('pid=([0-9]+)',y)==[str(reply)] and reply in t and t[reply]['uid']!=uid
                body=re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus">.*?</i>','',y)
                assert html.unescape(re.sub('<[^>]*>','',body)).strip()==b[j].strip()
            else:
                assert all(s in html.unescape(re.sub('<[^>]*>','',y))for s in words.split())
        rows.append(['2599',str(pid),when,edit,str(j),str(reply or ''),str(i or ''),str(k or ''),role,sh(b[j]),sh(a[i])if i else '',sh(w[k])if k else '',f'https://github.com/lzjluzijie/beichao/blob/{N}/content/beichao/762399.md#L{h}-L{j}'])
    return rows
if __name__=='__main__':
    rows=verify(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('afterword-185.csv').open(encoding='utf-8-sig')as f:
        assert rows==list(csv.reader(f))
    print('2599 OK',len(rows)-1,'positions, 9 replies')
