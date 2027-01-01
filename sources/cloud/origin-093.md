# 093 · 2862《风起逍遥》与 S0261 的版本关系

## 两个账号，一部未完连载

[旧页题录](https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext/风起逍遥.txt#L7-L26)列北朝666813、[贴吧4794348007](https://tieba.baidu.com/p/4794348007)，署忧国骑士、伊格德拉修。北朝[第186行](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/666813.md#L184-L188)称该帖为暂修版，[第1788行](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/666813.md#L1780-L1788)由作者自证两个账号。第1822行的授权指军队调动。未见允许公开库转载该稿的明示许可。

[十件分段表](origin-093.csv)依次核旧页、北朝、续校三套行号。第一至九件正文对应，第十件旧页767行与北朝3180行仅第53位不同，续校687行沿用旧页。续校第19、43、49、51行与旧页只差段末空白。第十件[北朝3104行](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/666813.md#L3102-L3108)记2017年9月1日10时09分编辑，晚于旧页所列最近更新日期。作者[3218行](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/666813.md#L3216-L3218)仍在征询后续情节。保留十件连载，未查到独立第十一件。

## 另署改编

- [官坛17028](https://lgqmonline.top/thread-17028-1-1.html#pid532562707)署安娜其。十二辑附录001第5行自述取材《风起逍遥》《海述祖淳安当官记》《帝国化学工业传奇》等，目录另有原7、原8、原9的标注。附录003为修改说明，附录005的[发文532565828](https://lgqmonline.top/thread-17028-2-1.html#pid532565828)说明改编完结。这个完结标志仅用于改编稿。保留原作和改编两套编号、署名及全文候选资格。
- [040历史对照](intersections-040.csv)中，S0261原第2、4、6、7、8、9件与当时的2862整稿相交，分件覆盖量合计14,323归一字。原序1指当时按整稿记为一件，不能当作本次拆分后的第一章。此数沿用040口径，早于085第七件校订，未重算作新版覆盖量。2862在记录中归为历史分件，未列为已制分P。项目11集的9,932字交集另见[逐件表](episodes-040.csv)，不按交集删读。
- S0261的[八个既有标识](boundary-087.csv)、085稿1773至1819行、图示等问题仍待核。2862表中留意位置用续校行号，含空白、异文及可能涉及引唱的提示。仅保存位置和指纹，未新增正文副本或补写引唱。

## 复验

运行 `python3 check-origin-093.py 原书库 北朝库 补遗库`。可追加授权存档目录，复验2862十件、S0261原目录、修改说明和完结说明的字节指纹。公库基线取[092批](https://github.com/279760132/lgqm-supplement/tree/dccb2a5c71e02889ea2a65afcf2d396f09737a25/sources)。旧页和北朝的行段指纹含正文起止行，题号及楼首另列。续校分件从该件题号计至下一题号之前。各段取UTF-8，LF重连并补尾LF。比对正文段时跳过空行，旧页仅去行尾空白，北朝去行首尾空白，按段比较指纹。三者现存正文各342个非空段。
