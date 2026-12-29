# 太上老君维护说明

## 方法来源与维护

创作者：柳爷（柳爷不迷糊）。核心经验来自本人作品的创作意图、过程与反馈复盘；作者口述的效果不等于逐条因果验证。保留经确认的原话和口播节选。完整私人语料不随仓库发布。

结构设计参考 [dontbesilent/dbskill](https://github.com/dontbesilent2025/dbskill)。去AI味观察框架参考 humanizer / Humanizer-zh，保留[第三方声明](../THIRD-PARTY-NOTICES.md)。

规则维护在 skills 及 references。修改后运行 `python3 scripts/build_views.py` 同步人读版、两份 Bot 和全景图（全景图内容在 `scripts/build_mindmap.py` 里维护），再运行 `python3 scripts/check_package.py` 检查分发完整性。电脑包始终从程序新建的空白目录生成，网页和 README 使用同一对文件。桌面文件夹自带的「太上老君技能.zip」仅使用同一次新建的单技能目录，入口 SKILL.md 放在包根部，供需要单独导入的工具使用。不要压缩任何人用过的目录。检查会用 `skills/taishang-laojun/scripts/ai_tell_linter.py` 扫技能文字里的假对比句式，确实需要保留的（引用原话、纠正事实）写进 `scripts/ai_tell_allow.txt`。

## 许可

本体沿用 [CC BY-NC 4.0](../LICENSE)。第三方内容见其原许可；本说明不另授商业使用权。使用者的个人素材、底味和客户资料不进公共仓库。
