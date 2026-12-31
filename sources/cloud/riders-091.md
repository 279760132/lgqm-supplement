# 骑兵两稿分件定位与中元大祭旁证

[旧页、存稿与整理本对照](riders-091.csv)按原文件从1起算。旧页区间按原文各行以 LF 连接，末尾再加一个 LF 后计算 SHA-256。2619 存稿取028批整理本，2837取续校本，两者都保留。行段中各个非空行按序对应，空行仅作排版。第十二节沿用028批存段，旧991至1069不参与本次取稿。只有第十五节1171一行取两处来源。

## 2619 玻璃剑

- [题录与分节说明](https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext/玻璃剑.txt#L26-L36)标完结，分节出自维基编辑。旧762仅余开引和一个字，1272标有缺段，1276从半句起。首尾两处引号虽可抵消，仍缺文字。旧1373、1377则为同一发言跨越编辑分节，保留引号。
- [第十五节](https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext/玻璃剑.txt#L1288-L1294)旧1288第79至97、99至202字符分别与旧1290第1至19、21至124字符完全相同。后行有一字异写、六字服饰细节、衣名及标点差异。旧475、1170、1294均可佐证后行衣名。取旧1288前78字符，接旧1290全行，存稿1173与1175另存附录3。旧1288首字仍存。此为同页重段的编辑取舍，非作者另发修订。
- 旧534图一说明补入附录5，未取得图片。旧1292的百分数为图像参数，存稿1177的占位单列附录1。附录4沿用原骑兵设定。旧978和1536两次征询读者意见分存附录6与2。

## 2837 银色骷髅头——骠骑兵的荣耀

[旧页](https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext/银色骷髅头——骠骑兵的荣耀.txt#L11-L52)标未完，29至49行从谈话中段起、以逗号止。旧27图说与52作者更新声明另存。署名同为先遣小组226号，人物及训练题材与前作关联。[北朝贴吧目录](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/613300.md#L1712-L1726)分别列3864135044与3544534851，[同人目录](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/652460.md#L1144-L1146)也分列。镜像对应613300行1710、1724以及652460行928、930。未拿另帖填2619断口。两页版权模板、征询及谢绝催更均未给出本项目跨站全文转载许可。

## 2086 中元大祭众生相

[旧页](https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext/中元大祭众生相.txt#L25-L31)29、30、31行对应022存稿5、7、9行。30明示巨头部分暂缺。此作据题录为南朝3666941，另作2475《明末对琼山大祭的文字记录》为南朝3661927，早六日，系两份见闻。[北朝目录](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/652460.md#L742-L744)与同源镜像526、528分列。正篇第四卷[宗教人士](https://github.com/lzjluzijie/lgqm/blob/d0792c9149e555cbb346868e5d5db5d8b63b2bad/content/0004/0107.md#L80-L176)和[胜利阅兵](https://github.com/lzjluzijie/lgqm/blob/d0792c9149e555cbb346868e5d5db5d8b63b2bad/content/0004/0108.md#L8-L22)可对照法会、安葬和悼念活动，未见可据以补入的同署缺段。保留2086全部存文及缺段说明。

运行 `python3 check-riders-091.py 原书库 北朝备份 [同源镜像 [经授权的私存库]]`。前两项为本地 Git 仓库。可选镜像为 lzjluzijie/lgqm-sjk。提供私存库后按历史选本复算；若已有091分件，同步校验各正文、分章和附录。脚本不联网，不改动文件。
