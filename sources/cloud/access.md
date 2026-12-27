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
