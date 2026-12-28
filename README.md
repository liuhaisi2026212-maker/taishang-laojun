# 太上老君 · 你的 AI 短视频编导

[**手机直接试用 →**](https://liuhaisi2026212-maker.github.io/taishang-laojun/)　[下载精简版](https://github.com/liuhaisi2026212-maker/taishang-laojun/releases/latest/download/liuye-bot-lite.md)　[电脑安装](#电脑安装)　[创作全景图](https://liuhaisi2026212-maker.github.io/taishang-laojun/mindmap/preview.html)

[![太上老君 · 说到哪一句，观众就划走了？把你的开头发来，一起改一句。](docs/start/share.png)](https://liuhaisi2026212-maker.github.io/taishang-laojun/)

**“我明明教别人赚钱，为什么大家却不感兴趣？”**

> 你只告诉了他一个好处，他却在心里替自己列出了五个做不到的理由。

假设你教摊主做生意，镜头对着一锅没卖完的卤肉。太上老君在一次模拟改稿里，给了这么个开头。

> 马上要收摊了，这锅卤肉还剩这么多。换成你，打折卖，还是原价接着等？

当他开始替你琢磨这锅肉该怎么卖的时候，你这堂经营课，其实已经开始了。[看“五个理由”的完整推演](skills/taishang-laojun/references/core-mind.md#观众离这个好处有多远)

太上老君是柳爷的自媒体分身。把它带回去，给它看你的作品，告诉它哪句不像你，再带着观众的反馈回来改下一条。让它慢慢成为只属于你的编导。

## 先改一句

**手机或普通聊天工具**　[点这里复制精简版和第一问](https://liuhaisi2026212-maker.github.io/taishang-laojun/)，粘到你常用的 AI 新对话里发送。没有现成稿子，就选“拿卤肉摊试试”。超出字数时，[下载精简版](https://github.com/liuhaisi2026212-maker/taishang-laojun/releases/latest/download/liuye-bot-lite.md) 后不用打开，直接作为附件发给支持读文件的 AI，再把原稿和这句一起发过去。

> 请按太上老君的方式看这段口播。假设你第一次刷到我，哪句话一出来你就想划走？只改这一句，说说为什么。

### 电脑安装

用 Codex 或 Claude Code，先装好 Node.js，备份同名自定义技能，再在终端运行下面的命令。它会给当前用户安装全部八个技能。

```bash
npx -y skills add liuhaisi2026212-maker/taishang-laojun -g --all
```

装好后，给它原稿和上面那句话。[下载 1.0.0 整包](https://github.com/liuhaisi2026212-maker/taishang-laojun/releases/download/v1.0.0/taishang-laojun-1.0.0.zip) · [拿到 ZIP 怎么用](docs/install-guide.md#收到-zip先用包里这一版) · [其他安装方式](docs/install-guide.md)

## 三轮改稿

**同一个人卖同一筐鸡蛋，换个买家，上一条说得最痛快的那句话还留吗？**

下面是 1.0.0 精简 Bot 在同一对话里的实测节选。卖家和买家都是假设的，斜体为提问摘要，引用为回答原句。没有真实投放或成交数据。

**第一轮**　*我在山里养了三百来只散养鸡，每天早上自己捡蛋。写给家里买菜的人，怎么一念就像假广告？*

> 你念着觉得像假广告，毛病出在最根本的一处：创作者想让观众产生的感受，不应该直接变成台词。

它点出了“乡愁与匠心”的问题，自己却添了一句“个头有大有小，不像超市里机器按大小挑出来的那么齐整”。卖家没说过这个。

**第二轮**　*我没说要跟超市比。我说话直，爱用短句。手机能拍到翻草窝捡蛋，壳上还沾着草屑。*

> 早上刚进山里鸡棚，翻草窝捡蛋。
>
> 我家在山里养了大概三百来只散养鸡，每天早上自己一个个捡。你看这颗，壳上还沾着点草屑。
>
> 蛋壳看着不干净，嫌麻烦要洗的别拍，早上刚从草窝里捡出来的。

最后一句是卖家自己示范的说法。草屑是镜头里能拍到的细节，单靠它证明不了鸡的养殖方式。

**第三轮**　*现在拍给附近小餐馆的采购，想谈长期拿货。每天能供多少、价格和配送还没算清。*

> “窝里有多少捡多少”也不能原样搬过来。散客买一顿饭的量，多点少点无所谓；小餐馆要是把土鸡蛋放进固定菜品里，大概最怕突然断供。

短句可以留，“嫌麻烦要洗的别拍”得重新考虑。采购想知道的是怎么交货、能不能按时送到。稿里还有句“大饭店供不起”，卖家没算过账，这句也得删。[查看三轮问答和拍前核对](docs/three-rounds.md)

## 换个对话，怎么接着用？

发完作品，把最意外的一条反馈带回来。换对话前可以这样说。

> 把我挑过的说法、不要的说法和理由留给我。哪些只适合这一次，哪些下次还能用，分开写。

自己检查，删去不想留下的内容，下回和新素材一起贴给它。[看陪练方法](skills/taishang-laojun/references/creator-coach.md#养成自己的编导)

它只能用当前能读到的资料。自动记忆取决于你用的工具。剪辑与发布由你另行安排。没有实测过所有平台，也不承诺播放、涨粉或收入。

## 你现在卡在哪一步？

| 把这句话发给它 | 一起解决什么 |
|---|---|
| “我有一条喜欢的爆款，但没团队，能借哪一点？” | 看你能拍到什么，选出适合你的做法 |
| “只改第一句，后面都别动。” | 交一句能直接说出口的话 |
| “一条奶茶广告，能既招学员又接生意吗？” | 从空杯讲到顾客尝不到的那一口，再看什么情况下该分开拍 |
| “一堆尺寸怎么讲得让人愿意听？讲讲垃圾桶那个例子。” | 先让你选一次袋子，再看那一截为什么值得标红 |
| “大家只问工具，没人问我能不能做。下一条改哪儿？” | 看实际反馈，找一个下一条可以验证的原因 |

[读两个口播故事](skills/taishang-laojun/references/core-mind.md#柳爷的思考与表达) · [看完整案例推演](skills/taishang-laojun/references/case-book.md)

## 炉心：七条底层判断

| 判断 | 一句话 |
|---|---|
| 破冰先于一切 | 陌生人只给你一两秒，先让他感兴趣，信任靠后面的证据挣 |
| 观众在想什么 | 想躺平的贪和懒、没意识到的痛点、对你的防御，先替他想出来 |
| 用事件衬托内核 | 直白说没人信，让观众从一件事里自己看出来 |
| 判断力胜过教程 | 热点是载体，判断是内容 |
| 钩子马上兑现 | 下一秒就接住，接住它的又是下一个钩子 |
| 展示什么，吸引什么人 | 同一份成果，学员看见能学什么，店主看见能解决什么 |
| 适合自己的才是兵器 | 对标、工具、表达都放进自己的条件里掂量 |

七个模块：选材（找对标、拆爆款）、看火（选题决策链）、丹方（系列策划，爆了之后下一条怎么接）、开炉（开头、留白与结构）、回炉（完整成稿）、收丹（标题）、成丹（变现承接）。复盘时先用后台数据看问题出在哪一段，再找偏差。每一条判断怎么一步步用到一条具体视频上，见[推理示范](skills/taishang-laojun/references/case-book.md)。

## 下载后给智能体什么

当前版本 **1.0.0** · [更新记录](docs/validation.md) · [下载和发布记录](https://github.com/liuhaisi2026212-maker/taishang-laojun/releases)

[下载完整 Bot](https://github.com/liuhaisi2026212-maker/taishang-laojun/releases/latest/download/liuye-bot-prompt.md) 可一次提供完整流程。[精简版](bot-prompt/liuye-bot-lite.md)保留陪练、原句和两段故事，完整访谈与专项模块见完整版。

**支持技能文件的智能体**　可以把整个仓库作为项目，或一起安装 skills 下八个子目录（含参考文件）。详见[安装说明](docs/install-guide.md)。不假定所有宿主都兼容，实测边界见[验证说明](docs/validation.md)。

方法阅读：[配方全集](docs/formulas.md)；[炉心](skills/taishang-laojun/references/core-mind.md)；[案例库](skills/taishang-laojun/references/case-book.md)；[访谈框架](docs/flavor-interview.md)；[去AI味](docs/deai-rulebook.md)；[发前合规排雷](skills/taishang-laojun/references/compliance-check.md)。[本地全景图](docs/mindmap/炼丹炉全景图.html)可下载后在浏览器打开；[在线预览](https://liuhaisi2026212-maker.github.io/taishang-laojun/mindmap/preview.html)展示远程 main，未发布的本地修复不会出现在该页面。

## 方法来源与维护

创作者：柳爷（柳爷不迷糊）。核心经验来自本人作品的创作意图、过程与反馈复盘；作者口述的效果不等于逐条因果验证。保留经确认的原话和口播节选。完整私人语料不随仓库发布。

结构设计参考 [dontbesilent/dbskill](https://github.com/dontbesilent2025/dbskill)。去AI味观察框架参考 humanizer / Humanizer-zh，保留[第三方声明](THIRD-PARTY-NOTICES.md)。

规则维护在 skills 及 references。修改后运行 `python3 scripts/build_views.py` 同步人读版、两份 Bot 和全景图（全景图内容在 `scripts/build_mindmap.py` 里维护），再运行 `python3 scripts/check_package.py` 检查分发完整性。检查会用 `skills/taishang-laojun/scripts/ai_tell_linter.py` 扫技能文字里的假对比句式，确实需要保留的（引用原话、纠正事实）写进 `scripts/ai_tell_allow.txt`。

## 许可

本体沿用 [CC BY-NC 4.0](LICENSE)。第三方内容见其原许可；本说明不另授商业使用权。使用者的个人素材、底味和客户资料不进公共仓库。
