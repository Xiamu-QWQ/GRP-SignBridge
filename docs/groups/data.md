# 数据采集组：从规范到版本交付

本方向负责词表、参考与许可、采集规范、质量检查、清单及划分版本。80 词是目标，不能把空表或计划写成已完成数据集。所有协作者对整个仓库有相同写入权限，自行认领任务并互相 review；本页不绑定个人名单。

## 1. 先读规范、确认数据去向

| 路径 | 本组工作 |
| --- | --- |
| `data/vocabulary.csv` | 标签、gloss、动作/变体、来源、词表版本 |
| `data/manifest.csv` | 可共享且已审核的匿名样本清单，当前结构见数据说明 |
| `data/sources/README.md` | 来源、许可及训练/展示用途 |
| `data/splits/README.md` | 按签者/源视频分组，隔离验证和最终测试 |
| `data/raw/`、`data/processed/` | 本地数据位置占位；仓库只保留占位文件 |
| `docs/data-governance.md` | 访问、版本、撤回和交付责任 |

先按 [数据说明](../../data/README.md) 确认伦理实际批准、参与者同意和受限存储；材料完成不等于获批。原始/处理后真人视频、身份对照、签字、保密互评、模型权重和凭据不进代码库；特征、关键点及元数据也不能未经审查直接提交。

CSV 保留现有表头、UTF-8 编码和稳定 ID；含逗号等内容按 CSV 规则引用，不随意重命名字段。未知事实留待确认，不编造来源、许可、校验值、质量通过或版本。改结构先和算法组约定并更新说明。

首次 clone 与 Python 环境见 [CONTRIBUTING](../../CONTRIBUTING.md)。以下命令在仓库根目录执行；先领取自己的 Issue，确认文件范围和小交付。

## 2. 每个新任务：同步 develop，再建唯一短分支

先把 `123`、`yourhandle` 换成自己的真实 Issue 和账号。下例是新增个人任务说明的教学流程，不代表已有任务或数据成果；不要复制别人的记录来当自己的完成结果。

```sh
git status
git fetch origin
git switch develop
git pull --ff-only origin develop
git switch -c docs/data-123-yourhandle-capture-notes
```

有未提交工作时先停下确认归属并保存。`--ff-only` 失败先请另一位成员检查本地分叉，不用 force 或 reset。继续已有任务只切回自己的任务分支，不重复建分支。

需要把集成更新带入正在做的任务时，在干净的任务分支执行 `git fetch origin`、`git merge origin/develop`；检查合并后的表结构和自己的改动，没有确认前不重新分配标签或数据划分。

## 3. 先完成自己的文件，再明确暂存

用编辑器新建 `docs/groups/data-123-yourhandle-notes.md`，写本任务采集/质检计划、待确认批准、数据交付字段和验收步骤。若文件已存在就改用自己的唯一名称，不覆盖他人；Git 不保存空目录。

```sh
git add docs/groups/data-123-yourhandle-notes.md
git diff --cached --stat
git diff --cached
python3 scripts/check_repository.py
python3 -m unittest discover -s tests/repository -v
```

上述是说明文档任务。实际更新 CSV 时，先核实内容可共享，再逐个暂存自己的文件，例如 `git add data/vocabulary.csv`；不要 `git add .`，也不要用强制 add 上传被忽略的数据。修改后重新暂存，因为仓库检查读 Git 索引。

## 4. 本组的适用检查

- 仅修改说明：核对链接、实际状态和相关仓库检查，不虚构已采集样本。
- 修改 CSV：核对表头、唯一 ID、来源/词表引用、实际文件校验值和可共享范围；没有自动脚本时如实记录手工核对方法与结果。
- 修改划分：同一签者按约定隔离，同一源视频的切片和增强不跨集合；记录 dataset、vocabulary、split 版本及负责人，保留最终测试用途。
- 数据交付：明确可用词数、样本数、质量状态、版本与受控获取方式；无法共享的清单留在受限存储，仓库不放私有下载链接、令牌或身份信息。
- 改共享契约时：按 CONTRIBUTING 安装开发依赖，运行 `python3 -m unittest discover -s tests/contracts -v` 并请使用方 review。

词表仍有草案、样本仍未验收或批准未确认时直接注明。检查通过不证明 ASL 动作正确、伦理批准或跨人识别准确；失败和后续重跑按 [测试记录](../testing/README.md) 分开保存。

## 5. Commit、push，发 PR 到 develop

检查后有改动就重新暂存并复查。本例提交的是自己的计划说明，commit 不声称数据已完成：

```sh
git commit -m "docs(data): record capture and quality plan"
git push -u origin docs/data-123-yourhandle-capture-notes
```

后续同分支的新 commit 可直接 `git push`。GitHub PR 的 **base 选 `develop`，compare 选自己的任务分支**；关联 Issue，列实际改动、核对方法、证据和未完成项。请另一位成员 review；标签、格式或划分变化要请算法组共同核对。

不要直推 `main`/`develop`。保留真实失败和缺失项，适用检查和 review 完成后再合并；未跑的测试写“未运行及原因”，不能粘贴虚构的通过记录。

## 6. 合并后同步，再开始下一项

确认 PR 已合并、自己的改动已提交后：

```sh
git fetch origin
git switch develop
git pull --ff-only origin develop
```

下个任务从更新后的 `develop` 新建短分支；不要在已合并任务分支继续堆工作。确认合并后可清理任务分支，不删除共享分支。

## 7. 首轮或临时联调可用 team/data

先约定本轮 Issue 和负责人。首次建立本地 tracking 分支：

```sh
git fetch origin
git switch --track -c team/data origin/team/data
git merge origin/develop
```

本地已有分支时用 `git switch team/data`、`git pull --ff-only origin team/data`，再合入已 fetch 的 `origin/develop`。tracking 不代表自动同步；本轮正常 commit 后可 `git push origin team/data`，仍通过 PR 集成到 `develop`。

组分支只做短时协作，活跃期间同步 `develop`，完成后及时集成；日常默认仍从最新 `develop` 开短任务分支。

## 8. 冲突与周五交付

冲突时用 `git status` 找文件，和相关作者共同核对 CSV 的 ID、引用与版本，不能机械“全选本地/远端”；解决后明确暂存、按 Git 提示完成合并并重做适用检查。不用 `push --force`、`reset --hard` 或覆盖文件丢弃工作。

周五导师会前提供真实 PR、数据版本、核验结果和阻塞链接。没有实际数据就汇报规范/工具与待办；轮值及其他约定见 [团队协作](../team-workflow.md)。
