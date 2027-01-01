# 第107批 · 80项选本复验与14条北朝固定发文编号

[第106批末](https://github.com/279760132/lgqm-supplement/tree/040652ea6f620770fdbd35e6ff615b083f31d2e3)的制作总表、云端 A 类、开工清单同为840项。[760项](text/index.csv)有公开全文。[原78项](scope-106.csv)加[本次复核的两项](release-additions-106.csv)共80项、219个正文分件、275,319个非空白字符，书目和分章目录已公开。80份整理正文、219个分件及分件顺序与公库记录逐一相符。未找到可以据此新增公开全文的许可。

## 从旧附录到独立选本

[分取记录](origins-106.csv)中的分取指纹对应带原题签的存本。[五份回帖对照](replies-107.md)中的拆分指纹对应去题签、未校字的原文。制作表使用校订后的选本指纹。下列为 SHA-256 前12位。

| 原号 | 原附录 | 第106批存本 | 去题签原文 | 整理选本 |
|---|---|---|---|---|
| 2622-02 | 017第1件 ec9a3be4cbae | 原1至23行 50986adb09c0 | 原5至23行 b5e6fce63d9d，670字 | 90032ad9e085，669字 |
| S0594-02 | 028第1件 b1561a8bb013 | 整件 b1561a8bb013 | 原1至11行，无另附题签 | b1561a8bb013，915字 |

- 2622-02《戴鄂回复》在[旧页第68至90行](https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext/琼山五君子墓碑记.txt#L68-L90)另署下水道里的鳄鱼。题签与署名单列为[附录](annex-106.csv)，12字，指纹 987e6497bd98。旧页74行对应去题签原文第3行，第21字为两处“能”中的前者。按[编辑校订](edits-106.csv)去一衍字。母稿的公开记录不含这份另署回信。旧页92行另起汉家天子使的题签。
- S0594-02《五皇之战》（回帖拟题）署项天鹰。北朝773055第148至158行六段与原附录、分取存本、整理选本完全同字节。第12行改编来源属于 bart 首帖。第136行系邀请另写，未提转载。两项均保留制作资格。

## 许可记录的发文编号

据[原始备份入口](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/README.md#L5)读取 thread.jsonl，核对其 SHA-256，未取用户表。下表均按同主题中唯一对应的发帖时间精确至秒匹配。七帖的发言数与文本版一致。行号取固定备份的发帖人行，发文编号为原记录 pid。

| 对应项 | 北朝主题及署名行 | 固定发文编号（依行序） | 用途 |
|---|---|---|---|
| S0594-02 | [773055](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/773055.md#L10-L158) 10、120、128、140 | 12314677、12316529、12316847、12317639 | bart 首帖、钟利时设想、bart 答复、项天鹰独立回帖 |
| 2275 | [704779](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/704779.md#L326-L360) 326、352 | 10132854、10132979 | 指定 Wiki 的请求及真红骑士的答复 |
| 2288 | [716499](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/716499.md#L452-L470) 452、462 | 10576222、10576574 | 指定 Wiki 的请求及夏秋的答复 |
| S0418-01、S0418-14 | [698606](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/698606.md#L2806-L2920) 2806、2912 | 10083592、10086282 | 指定 Wiki 的请求及薛定谔的猫DoA的答复。引用只带该楼开头，未提其他平台 |
| S0879 | [721244](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/721244.md#L1688-L2056) 1688、2054 | 10658643、10717421 | 赵学浩回帖、帖末请求 Wiki 收录，未见后续答复 |
| 2622-02同署 | [732352](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/732352.md#L2342-L2368) 2342 | 11021224 | 所附转载条件属于所引邓铂鋆的知乎回答 |
| S0594-02同署 | [726605](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/726605.md#L1004-L1010) 1004 | 10822626 | 讨论另作转往论坛 |

80项来源中58项指向原书库旧页、22项指向北朝备份。[原书库旧版说明](https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/README.md#L9)说明资料收集自互联网，未声称拥有版权。另查原书库、北朝、同源镜像及补遗库可检索的 GitHub 议题和评论，以授权、转载、版权及新增两篇署名等检索，未查得新增许可。仅据上述资料判断，不推断未收录的答复。

## 离线复核

`python3 -B check-rights-107.py 原书库 北朝库 补遗库 [授权存档] [--threads 文件]`

前三项依次为 lzjluzijie/lgqm、lzjluzijie/beichao、279760132/lgqm-supplement。指定授权存档后复核全部219个正文分件与两份原附录。默认核发文署名及时间，附加本地原始 thread.jsonl 或包含该文件的完整 ZIP 可复核原始文件 SHA-256 及14条发文编号、内容指纹。
