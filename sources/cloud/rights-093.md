# 093 · 历史作品和公开转载范围

[092批末](https://github.com/279760132/lgqm-supplement/tree/dccb2a5c71e02889ea2a65afcf2d396f09737a25/sources/cloud)781份达标书目已有760份公开正文。[前20份](scope-092.csv)及[郑家篇](release-additions-092.csv)共21份只公开书目，选本与当时制作总表核对一致。另核[八份历史稿](rights-093.csv)的题录、署名、页内说明及旧页指纹。八份旧页均标未完结。单篇是否收束由各自的选本校记另判。所核材料均未新增适用于公开库全文和分章的明示许可。

## 八份历史稿

- 2540《河马告白之刻》的旧页第10行指北朝12068。两个北朝快照均未见同号原稿。sadnesstear在北朝另有4帖9次同署发文，未见适用声明。
- 2143《云笈别录》旧页24至36、40至70行的23段，分别与[盗泉子首楼](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/19549.md#L10-L26)12至24行及[后发](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/19549.md#L54-L86)56至86行逐段归一同文。首楼26行说明借用ayooyoo段子，旧页未收。追到[北朝5448第30至42行](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/5448.md#L30-L42)，2011年10月4日署ayooyoo，题《咒车秘术》。旧36与北朝19549第24行全同，去掉句首两个省略号字符后，与5448第42行及[《髡事指录》旧938](https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext/髡事指录.txt#L937-L938)均172字符逐字相同，归一146字。项目2014原目录115对应分P114。这里是故事中的引文，整篇保留，不视作该分P的重复稿。保留原作者说明，未见授权公开转载整篇。
- 2083《两大集团》旧11、12行分别指[第一帖](https://tieba.baidu.com/p/3535454137)和[第二更](https://tieba.baidu.com/p/3535837465)。北朝同署daqunshan的采用字样见于另帖技术讨论。2762《若干年之后》旧11行题名邀请续写，未见跨站转载许可。
- 2465《无言》旧36行有作者关于设定冲突的说明。2112《临高旧世界机械维修记录》、2061《一百年后......》、2071《不能说的秘密》同为贴吧原发题注。没有把题录、版权模板或可读快照当作许可，未重试受限的贴吧入口。

## 署名复算

[42个检索署名](rights-names-093.csv)含可能别名和分署线索。复用[087的检索](check-rights-087.py)，增加跨站、公开发表、自由传播、授权范围等词。北朝固定快照内按发文头匹配，计数分别为非引用段、引用段和相邻前一异署楼命中的发文数。零命中只说明所查快照中未匹配，未据此合并不同平台账号。

- [510757第90、98行](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/510757.md#L90-L98)谈技术传播。另帖[746207第264行](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/746207.md#L260-L266)允许原作者酌改，未涵盖跨站发布整理全文。
- [704779第328至360行](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/704779.md#L328-L360)的答允范围为Wiki收录，680行为另一知乎答复的版权引文。同署另帖152651第44行要求注明新闻来源，未涉及郑家篇。

运行 `python3 check-rights-093.py 原书库 北朝库 同源北朝镜像 补遗库`。追加 `--byline` 可复算全部检索署名及定位摘要。旧页指纹按原书库历史口径取去文件头BOM、LF重连后的字节，不另加尾LF。题录行段含首尾，另补一个尾LF。段落归一只取字母和数字类字符并折叠大小写。发文摘要按帖号字符串、楼首行号排序，记录本人、引文及前一异署楼的命中行号，保留各行换行。
