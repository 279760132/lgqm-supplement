"""第178批。同作者两篇的叙事对应。参数为私库根、公库根。"""
import csv, hashlib, sys
from pathlib import Path

def sha(t):
    return hashlib.sha256(t.encode() if isinstance(t,str) else t).hexdigest()

def verify(v,p):
    with (p/'sources/cloud/catalog.csv').open(encoding='utf-8-sig') as h:
        cat={r['编号']:r for r in csv.DictReader(h)}
    anchors={
        '2575':{
            549:('起初收到的字卡','初晴','照片','蓬'),
            801:('第八章末','签合同','资质文件'),
            803:('现存下一章题','第十章 春忙'),
            805:('带回资金','潘建龙','流通券'),
            1061:('对两次交卡的指控','李丝雅','蓬','辞工','缘'),
            1101:('为开店求助','开店','找过初晴'),
            1103:('否认兑奖','兑奖','自己的钱'),
            1115:('获奖名单核对','获奖名单','没有潘建龙'),
            1143:('离境','驱逐出境','不受大宋欢迎的人'),
            1147:('开店前对话回忆','照片','缘'),
            1153:('离开时仍携带','缘','画片','口袋')},
        '2573':{
            233:('回忆篇界','第四章 回忆'),
            249:('被逐后续','潘建龙','沙洋','炸酱面厂','充公','赶出广州','九江'),
            269:('化名','潘建龙','龙建攀'),
            279:('行李中照片背字','潘建龙','照片','反面','缘'),
            645:('对照片的误读','初晴','缘字','股份'),
            657:('开厂求借及赠卡回顾','初晴','蓬字','开炸酱面工厂','借钱','缘字'),
            659:('说明为何未兑奖','两张卡','没有送出去'),
            661:('说明者','文德嗣')}}
    expected={'2575':'2f292c38fb9a136ad0886e245bfc1b3c7ba0ada25f43ca890b79a5a3e918b704','2573':'691aca10de078dec995ad00c64c9c80b273dac9ecf7e4b674f58a56bafc32f52'}
    output=[['编号','篇名','署名','历史及选本行','叙事位置','原字核对','历史行SHA256','选本行SHA256','选本SHA256','来源']]
    for k,b in [('2575','029'),('2573','044')]:
        src,=v.glob('library/*/历史底稿/25xx/'+k+' *txt')
        pick=v/'cloud'/b/k/'02 整理正文.txt'
        raw=src.read_bytes()
        book=pick.read_bytes()
        assert cat[k]['署名']=='杨静波'
        assert sha(raw)==expected[k] and sha(book)==cat[k]['存本SHA256']
        a=['']+raw.decode().splitlines()
        t=['']+book.decode().splitlines()
        if k=='2575':
            assert not t[802] and not any(l.startswith('第九章')for l in t)
        for i,(label,*tokens) in anchors[k].items():
            assert all(w in a[i] for w in tokens),(k,i)
            close=k=='2573' and i in [657,659]
            assert t[i]==a[i]+('”' if close else '')
            output.append([k,cat[k]['作品'],cat[k]['署名'],str(i),label,'旧选本仅行尾补闭引' if close else '一致',sha(a[i]),sha(t[i]),sha(book),cat[k]['来源']])
    return output

if __name__=='__main__':
    rows=verify(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('return-178.csv').open(encoding='utf-8-sig') as f:
        assert rows==list(csv.reader(f))
    print('2575 + 2573 OK',len(rows)-1)
