# 采集失败与访问受限 · 2026-12-27

仅记录实际测试的入口。站点级检查不计作逐篇核读，未重试验证码或使用登录凭据。原链接保留供后续有权访问者定位。

| 范围 | 测试结果 | 后续处理 |
|---|---|---|
| [官方论坛](https://lgqmonline.top/robots.txt)及同域作品馆 | 规则对 ChatGPT-User 和 GPTBot 禁止全站 | 停止自动取帖。用已归档发文号和作者自存版本比对 |
| [灰机 Wiki](https://lgqm.huijiwiki.com/robots.txt) | 返回人机验证页 | 转用[旧 Wiki 快照](https://github.com/lzjluzijie/lgqm/tree/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext) |
| [贴吧 4044509463](https://tieba.baidu.com/p/4044509463) | HTTP 403，百度安全验证 | 停止同站批量访问。其他帖不记为单帖失败 |
| [微信公众平台](https://mp.weixin.qq.com/robots.txt) | 连接通道返回 403，未到文章页 | 查《穿越科普馆》公开题注、作者提供的文件或转载目录 |
| [知乎专栏](https://zhuanlan.zhihu.com/robots.txt) | 通用规则限制文章路径 | S0401 保留[原作者自链](https://zhuanlan.zhihu.com/p/339377456)，另查下篇 |
| [LOFTER 作者页规则](https://fuck-aizen.lofter.com/robots.txt) | 禁止 /post/ | S0421 五个位置见[原表](../collection-13-links.csv)，不绕过登录 |
| [Caho](https://caho.ringoer.com/robots.txt) | HTTP 503，连接失败 | S0717 仅核到历史题录，待站点恢复 |
| [北朝 220491](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/220491.md#L20-L32) | 旧疑目《七点钟的元老们》作者 sugarman1202，两个位置仅见屏蔽提示 | 保留原排除结论，不尝试还原，不计入506条 |

可用来源包括[北朝旧帖](https://github.com/lzjluzijie/beichao/tree/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao)、[另一套北朝目录](https://github.com/lzjluzijie/lgqm-sjk/tree/d739be8b7104ac65f39880cc9f0e01a2737dcb7a/content/9025)和[原库](https://github.com/lzjluzijie/lgqm/tree/d0792c9149e555cbb346868e5d5db5d8b63b2bad/content)。两套北朝目录的同号帖不能算两篇，行号也不能混用。另查 shwdbd/lgqm_story 同人目录。my19940202/lgqm-wechat-ghz 为自动回复项目，未当作公众号正文。

## 005 · 晚到的约瑟

北朝两套公开镜像可读，同源存档只算一条证据链。查北朝作者名下25帖、书库及 GitHub 题名，未定位独立的第五部和《产能大爆炸》。官坛3197、7986沿用已存分件及发文号，未重抓受限页，无法确认当前楼层或更新。第十辑第155楼及北朝两处引唱仅记位置。见[分章](chapters-005.csv)和[资源提示](resources-005.csv)。

## 006 · 南洋各稿

北朝730237、730671同源镜像均可读。《吕宋归心》第九节题名在两镜像均可定位，未获第九节正文。GitHub 搜索第九节题名、两部作品异名、九曲通洋、婆罗洲铁塔公司及乐在其中2等线索，未找到可独立补稿的版本。未重试官坛、灰机验证页或其他受限入口。旧 Wiki 题录的更新日期不能证明更新章节数。

[44个官坛帖](leads-006.csv)只查题录与历史文本。若获得作者存档或经授权导出，优先核对999、3562的首末节与52节目录，再查4626及9327。音频覆盖仍待核。

## 007 · 两个北朝主题及第三方档案

北朝两帖与同源镜像可读。项天鹰作品的旧 Wiki 目录另有第23至50章，未重试验证页或受限知乎正文。按书名、异名、账号、后续副题及人物线索搜索 GitHub，未获可确认的补稿。Tiberium 另帖为讨论，未据同名作者补入。

[第三方档案说明](https://github.com/SuperLeven/cdts-fiction-archive/blob/0e809ab1964754aff6b3cd7c2e7d6424476e25ef/README.md)限制商业使用，两份文档第28行标明仅供存档。站点规则入口 [bbs.cdbook.info/robots.txt](https://bbs.cdbook.info/robots.txt) 返回 HTTP 523，未继续请求论坛帖子。保留历史整合帖号24272，不作为原作者确认。涉及年龄、内容和转载许可的核查仍未解决。完整存档不进入公开库。

[15项官坛线索](leads-007.csv)已按三名作者及副题核历史存本。未抓取受限站点，未把同名词句或人物表当正文。

## 011 · 旧卷、作者连载及公众号题注

GitHub 公开检索《铁堡血火》《林六郎落网》《三水大爆炸1636》、大图书馆续作、火神之花与署名、早餐及午餐系列、马袅钢铁厂罢工等，未定位可独立校补的作者版本。按《穿越科普馆》和《元老院会议记录》联查，所见为《张岱临高见闻录》第72节同一题注的不同存本。未重试验证页、受限论坛或公众号。历史公开链接与本次读到的文件分列。

[北朝763546第94至102行](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/763546.md#L94-L102)中近名账号称旧帖已失，建议改查Wiki。这是历史自述，未实测原帖现状。S0724、S0571、S0722均未得独立存本。官坛1349与5875不能由卷2206与2153直接销项。详见[逐条记录](leads-011.csv)。

## 2026-12-27 云端 012

遵守既有站点限制，未请求官坛原帖、贴吧和知乎正文。旧页及北朝固定版本可读。[43条线索](leads-012.csv)按题名、署名、帖号前缀与副题查档。GitHub 检索京口焚城录、宿务港的余波、江南髡戏、轺琼私录、黑旗舰队前传、炮击安平、北海联合渔业公司，每词首18条只见本项目记录。文物猎人与第二季合并短语未命中，不能据此断定无续作。原帖更新、私人授权及旧版外的制作范围待核。

## 2026-12-27 云端 013

沿用官坛、贴吧、灰机、知乎、Caho的限制记录。未访问受限作品页，目录仍是历史快照。[256个入口](locations-013.csv)和[38条记录](leads-013.csv)分别统计。排除本项目账号后，GitHub检索“临高纸老虎”四项均指向北朝613300、652460的两套镜像，“辽东攻略”结果只见两套北朝库。“扬子江战役”15项未能确认同稿。张随便的回忆、精文组篇、黑尔之役、道长告官记、宽永肥前运动、芳草地上的杨老师未命中。未检出不表示不存在。

[北朝698273第302至312行](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/698273.md#L302-L312)记录BuLR婉拒Wiki转载《启明星下》。本批只核原有档案，不另复制或公开正文。不得由此推断其余作品的授权情况。北朝634203第90行及635995第342行另有未经授权转贴提示。S0301、S0596、S0743沿用[原限制记录](../segments.md)。
