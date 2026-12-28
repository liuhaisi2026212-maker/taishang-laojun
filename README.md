# 太上老君 · 你的短视频编导

**“我明明教别人赚钱，为什么大家却不感兴趣？”**

> 你只告诉了他一个好处，他却在心里替自己列出了五个做不到的理由。

当前版本 **1.0.0** · [更新记录](docs/validation.md) · [下载和发布记录](https://github.com/liuhaisi2026212-maker/taishang-laojun/releases)

<a href="https://liuhaisi2026212-maker.github.io/taishang-laojun/mindmap/preview.html"><img align="right" width="108" src="docs/mindmap/overview.svg" alt="点开创作全景图"></a>

你说“用 AI 接商单”，他想的可能是“客户从哪儿来？”换成“昨晚剪口误那半小时，能不能省下来？”，他马上就能想起自己的事。[看看这五个理由](skills/taishang-laojun/references/core-mind.md#观众离这个好处有多远)。

这是柳爷的自媒体分身。把你卡住的那段稿子给它，听它说说观众可能在哪一句划走，再用你手头的东西改一次。

## 30 秒装上

```bash
npx -y skills add liuhaisi2026212-maker/taishang-laojun -g --all
```

装好后，对 Codex 或 Claude Code 说 **“用太上老君。假设你第一次刷到我，哪句话一出来你就想划走？帮我改一句。”** 把原稿一起贴上。

- **用聊天智能体**　下载 [精简陪练](bot-prompt/liuye-bot-lite.md) 或 [完整 Bot](bot-prompt/liuye-bot-prompt.md)，按工具支持的长度和附件方式使用。
- **手里有 ZIP**　直接打开解压目录，按[包内用法](docs/install-guide.md#收到-zip先用包里这一版)使用。上面的命令装的是 GitHub 当前版。
- [看看整张创作全景图](https://liuhaisi2026212-maker.github.io/taishang-laojun/mindmap/preview.html) · [其他安装方式](docs/install-guide.md)

## 改一次给你看

用户发来一段 AI 写的卖土鸡蛋口播，补了一句：“我家就在山里，鸡是散养的，大概三百只，我每天早上去鸡窝捡蛋。”

**AI 初稿**

> 在这个快节奏的时代，我们越来越难吃到一颗真正的好鸡蛋。今天，我想和大家分享我们家的土鸡蛋。我们的鸡生活在广阔的山林中，自由觅食，每一颗鸡蛋都凝聚着大自然的馈赠。它不仅营养丰富，更承载着满满的乡愁与匠心……让我们一起守护这份纯粹。

**炼丹炉改完（早期改稿测试实录）**

> （蹲在鸡窝边，手里拿着刚捡的蛋）<br>
> 网上卖土鸡蛋的那么多，你肯定在想，哪来那么多真土鸡。<br>
> （镜头扫一下鸡窝和后面的山）<br>
> 我家就在山里，养了三百来只，散养，白天满山跑。<br>
> 每天早上我就来这儿捡蛋。（从窝里摸出一个，递到镜头前）你看，今天早上的，还热乎。<br>
> 鸡就这么多，蛋也就这么多。

追问为什么这么改，就能看出这里的取舍。刷到土鸡蛋的人，心里第一句是“网上卖的哪有那么多真的”，开头直接把这句说出来，下一秒用捡蛋的画面接住；“营养丰富”你没测过，删掉；“还热乎”只有刚捡出来时拍才成立。

## 用得越久，怎样让它越像你的编导？

第一次，给它一段你真的说过的话。第二次，指出它改得最不像你的那句，亲口改给它听。等你发完作品，把最意外的一条反馈也带回来。

比如你说“别写匠心，我平时就说还热乎”。下一条卖的换成了别的东西，它该学到的是你愿意拿一个眼前能验证的细节说话。把“还热乎”贴到每条稿子里，味道就不对了。

**换对话前可以这样说**　“把我挑过的说法、不要的说法和理由留给我。哪些只适合这一次，哪些下次还能用，分开写。”自己检查，删去不想留下的内容，下回和新素材一起贴给它。[看陪练方法](skills/taishang-laojun/references/creator-coach.md#养成自己的编导)。

它只能用当前能读到的资料。自动记忆取决于你用的工具。它能写稿、帮你设计验证办法和交接拍摄意图，剪辑与发布由你另行安排。没有实测过所有平台，也不承诺播放、涨粉或收入。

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

**只想给一份文件：** [Bot版完整流程](bot-prompt/liuye-bot-prompt.md)。智能体的[精简版](bot-prompt/liuye-bot-lite.md)保留陪练、原句和两段故事，完整访谈与专项模块见完整版。

**支持技能文件的智能体：** 整个仓库作为项目，或一起安装 skills 下八个子目录（含参考文件）。详见[安装说明](docs/install-guide.md)。不假定所有宿主都兼容，实测边界见[验证说明](docs/validation.md)。

方法阅读：[配方全集](docs/formulas.md)；[炉心](skills/taishang-laojun/references/core-mind.md)；[案例库](skills/taishang-laojun/references/case-book.md)；[访谈框架](docs/flavor-interview.md)；[去AI味](docs/deai-rulebook.md)；[发前合规排雷](skills/taishang-laojun/references/compliance-check.md)。[本地全景图](docs/mindmap/炼丹炉全景图.html)可下载后在浏览器打开；[在线预览](https://liuhaisi2026212-maker.github.io/taishang-laojun/mindmap/preview.html)展示远程 main，未发布的本地修复不会出现在该页面。

## 方法来源与维护

创作者：柳爷（柳爷不迷糊）。核心经验来自本人作品的创作意图、过程与反馈复盘；作者口述的效果不等于逐条因果验证。保留经确认的原话和口播节选。完整私人语料不随仓库发布。

结构设计参考 [dontbesilent/dbskill](https://github.com/dontbesilent2025/dbskill)。去AI味观察框架参考 humanizer / Humanizer-zh，保留[第三方声明](THIRD-PARTY-NOTICES.md)。

规则维护在 skills 及 references。修改后运行 `python3 scripts/build_views.py` 同步人读版、两份 Bot 和全景图（全景图内容在 `scripts/build_mindmap.py` 里维护），再运行 `python3 scripts/check_package.py` 检查分发完整性。检查会用 `skills/taishang-laojun/scripts/ai_tell_linter.py` 扫技能文字里的假对比句式，确实需要保留的（引用原话、纠正事实）写进 `scripts/ai_tell_allow.txt`。

## 许可

本体沿用 [CC BY-NC 4.0](LICENSE)。第三方内容见其原许可；本说明不另授商业使用权。使用者的个人素材、底味和客户资料不进公共仓库。
