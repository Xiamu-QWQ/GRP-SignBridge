# 第三组：核心算法 / API 操作指南

所有协作者对整个仓库有相同写入权限，本页只按算法/API 工作方向提供指南，不绑定个人名单。先读 [参与开发](../../CONTRIBUTING.md)、[协作约定](../team-workflow.md)、[API 契约](../api-contract.md)、[算法边界](../../recognition/README.md) 和 [API 边界](../../api/README.md)。

## 主责与当前状态

- 共同维护视频预处理、特征、训练、评估、推理入口及模型适配；与第一组完成预测接口和 Web 联调。
- 阶段A已有实际运行的ASL文件推理CLI，见 [复现说明](../stage-a-reproduction.md)；连续缓冲和可调用的预测API尚未实现。v0.1契约与手写fixture仍只用于原孤立词接口，`server.mjs`只预览静态网站。
- 当前按 [实施方案](../algorithm-plan.md) 先复现ASL整句权重，再做连续短句试采和缓冲；词级小词集可保留为对照。80词是覆盖目标，阶段A三个公开训练片段不代表已经覆盖80词。
- 与第二组先核对数据版本、标签、动作参考和按签者划分；最终测试集不用于调参，增强只用于训练。
- 训练和推理共用相同的解码、采样、点位归一化、tokenizer与语言任务配置；词级对照另保留标签映射。具体策略随实现记录，不预先承诺模型效果。
- 组内一人实现、另一人复现和复核；两人都应能运行关键链条，并说明自己的实际贡献。

## 第一次取得仓库

获得私有仓库邀请后，使用自己的 GitHub 账号；已克隆过就跳过这两行。

```sh
git clone https://github.com/Xiamu-QWQ/GRP-SignBridge.git
cd GRP-SignBridge
```

## 每个小任务：同步、建分支、提交、PR

先在 Issue 写明任务、主责、输入版本、交付和验收方式。下面用“补推理入口说明”演示 Git 流程，不表示推理功能已经完成。运行前把 `123` 和 `yourhandle` 换成自己的真实 Issue 编号和账号，避免多人使用同名任务分支。

```sh
git status --short --branch
git fetch origin
git switch develop
git pull --ff-only origin develop
git switch -c docs/ai-123-yourhandle-inference-notes
```

`fetch` 取得远端信息；`pull --ff-only` 只允许快进同步。先确认工作区干净再切分支；分支名每项任务重新取，已存在时不要重复创建。

`team/ai-api` 是首轮或短时联调入口；日常从 `develop` 建短任务分支，及时通过 PR 集成。不要让整组长期只在组分支累积成果。

完成编辑后，先检查差异。以下假设只改了两份说明；实际执行时，把 `git add` 后的路径换成**自己本次改动的明确文件**。

```sh
git status --short
git diff -- recognition/README.md api/README.md
git add recognition/README.md api/README.md
git diff --cached --stat
git diff --cached
```

不要用 `git add .` 收集整目录。若误暂存了这份说明，可执行 `git restore --staged recognition/README.md`；该命令只取消暂存，不删除本地文件。

按下节执行适用检查并记录真实结果，然后提交、推送自己的任务分支：

```sh
git commit -m "docs(ai-api): explain inference entry and environment"
git push -u origin docs/ai-123-yourhandle-inference-notes
```

在 GitHub 选择 **Compare & pull request**，确认 `base: develop`、`compare` 为自己的 `docs/ai-123-yourhandle-inference-notes` 分支；关联真实 Issue，填写改动、验证、证据和未完成项，请另一位成员 review。接口改动邀请第一组，数据约定改动邀请第二组。合并后再从更新的 `develop` 开下一项任务；日常不直接提交到 `main`/`develop`。

## 检查、版本与证据

契约检查使用 Python 3.12，兼容 3.11+；先确认版本，再建立本机虚拟环境：

```sh
python3 --version
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python scripts/check_repository.py
python -m unittest discover -s tests/repository -v
python -m unittest discover -s tests/contracts -v
```

Windows PowerShell 的激活命令为 `.venv\Scripts\Activate.ps1`；其他环境步骤见参与开发文档。已建好环境时只需激活，不必每次重建。

- 仓库检查读取 Git 索引，先暂存本次文件；修改后需重新暂存再检查。它只能减少误提交，不能替代人工审查。
- 契约测试通过只表示 schema/fixture 一致，不能写成 API 可调用、ASL 正确或识别率已验证。未运行的检查写明原因。
- 新算法/API 的运行命令和必要测试随实现提供；纯文档改动核对事实与链接，不虚构实验。
- 使用 [实验模板](../experiments/TEMPLATE.md) 和 [测试记录](../testing/README.md)：记录代码 commit、dataset/split、模型 ID/哈希、配置与随机种子、API 契约版本、环境、命令和实际结果。
- 用 `git rev-parse HEAD` 查看当前 commit；未提交运行应注明存在本地改动，不能冒称对应干净提交。失败记录保留，并链接后续重跑。

## 接口变更与数据边界

请求入口为 `POST /api/v1/predict`，当前字段、限制和状态以 [契约草案](../api-contract.md) 为准；具体技术栈尚待第一、三组确认。

改请求字段、响应状态、标签、版本或错误规则时，同步修改 `contracts/` 的 schema、OpenAPI、示例、契约测试和使用方说明，并邀请第一组 review。先标明模拟适配，再切换真实服务；不能靠固定返回成功词完成联调。

手写示例保持 `example_only: true`，真实响应才使用 `false`；内部得分不等于正确率。模型未加载应返回明确不可用状态，错误信息不暴露堆栈、私人路径或参与者文件名。

原始/处理后参与者材料、身份对照、签字、`.env` 和密钥均不 push；放在批准的受限位置。用户授权的公开资产限于 `artifacts/stage-a/`、`data/public/how2sign-daily/`、`data/public/how2sign-context/`，二进制使用Git LFS且与各自锁定清单一致；提交前运行仓库检查。`.env.example` 仅有变量名与占位符；参与者材料也不传 CI 或未经批准的外部 API。

## 本地改动、冲突或推送被拒时

`git status --short` 的 `??` 是未跟踪文件，不会显示在普通 `git diff` 中。逐个检查来源；与本任务无关或含敏感内容时先停下整理，不整批暂存、不执行清理或覆盖命令。已有未提交工作先安全保留并与同伴确认，再切换分支。

`pull --ff-only` 或 push 被拒时，先 `git fetch origin`、`git status`，再用 `git log --oneline --decorate --graph -12` 查看分叉，与同伴确认原因；不要反复推送或覆盖远端。

自己的任务分支需要接入最新 `develop` 时，确认工作区干净且当前就在任务分支，再执行：

```sh
git fetch origin
git merge origin/develop
git status
```

发生冲突就共同阅读冲突两侧，保留正确实现，删除冲突标记；只暂存解决好的具体文件，重新检查，再 `git commit`、正常 push。不确定时，在本次合并进行中用 `git merge --abort` 退出并求助。不要用 force push、`reset --hard`、删除文件或重写共享历史解决问题；误推敏感材料及时通知负责人并处理凭据撤销，不能只删当前文件就认定风险已消失。
