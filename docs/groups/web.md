# Web 前后端组：从开工到合并

本方向复用现有网站，完成单个 ASL 词视频的文件选择、预测服务接入、候选文字与用户确认。所有协作者对整个仓库有相同写入权限，各组自行认领任务并互相 review；本页不绑定个人名单。

## 1. 先找到自己的工作区

| 路径 | 当前用途 |
| --- | --- |
| `dist/js/studio.js`、`dist/studio.css` | 现有工作台与交互，优先复用 |
| `dist/` 其他文件 | 官网、页面、样式与本地素材 |
| `server.mjs` | 静态预览服务，不是预测 API |
| `api/`、`contracts/` | 与算法/API 组共同确认的实现边界和契约 |
| `tests/`、`QA.md` | 自动检查与浏览器验收入口 |

现有工作台有摄像头预览和样例交互，没有上传和真实识别。schema/fixture 也不是运行中的服务。先与算法/API 组约定服务负责人、请求响应和运行方式；等待服务时可做明确标注的模拟适配。

首次 clone、Node/Python 环境见 [CONTRIBUTING](../../CONTRIBUTING.md)。下列命令都在仓库根目录执行；先领取 Issue，确认自己的文件范围，避免两人同时改同一段。

## 2. 每个新任务：同步 develop，再建唯一短分支

`123` 和 `yourhandle` 都是教学占位，先替换成自己的真实 Issue 编号、账号，再运行整组命令。不要原样提交别人的任务内容；示例是一项新增说明文档任务，不是已存在的分工或成果。

```sh
git status
git fetch origin
git switch develop
git pull --ff-only origin develop
git switch -c docs/web-123-yourhandle-upload-notes
```

`git status` 有未提交工作时先停下，确认归属并妥善保存，不要硬切分支。`--ff-only` 失败表示本地与远端有分叉，先请另一位成员检查，不用 force 或 reset 覆盖。

这是“新任务”的流程；继续已有任务时切回自己的任务分支，不重复建同名分支。需要同步集成更新时，在干净的任务分支上执行 `git fetch origin`、`git merge origin/develop`，处理合并后重新检查。

## 3. 做一个真实的小交付，再暂存明确文件

教学示例：用编辑器新建 `docs/groups/web-123-yourhandle-notes.md`，写本任务的上传交互计划、待确认接口、验收步骤和未实现项；文件已存在就换自己的唯一名称，不覆盖他人的记录。Git 不保存空目录。

```sh
git add docs/groups/web-123-yourhandle-notes.md
git diff --cached --stat
git diff --cached
python3 scripts/check_repository.py
```

实际功能任务把文件名换成你真正修改的文件，逐项 `git add`；不要直接 `git add .`。检查暂存内容是否混入他人工作、视频、凭据或无关文件。仓库检查读 Git 索引，所以新增文件先暂存再检查；修正文件后要重新暂存。

仅修改说明时，核对链接和真实状态即可。修改 Web 实现还要运行：

```sh
npm run check
npm test
python3 -m unittest discover -s tests/repository -v
npm start
```

打开 `http://127.0.0.1:4173/#/studio` 按实际改动手工检查，完成后用 Ctrl+C 停止预览。若改契约，先安装 CONTRIBUTING 中的 Python 开发依赖，再运行：

```sh
python3 -m unittest discover -s tests/contracts -v
```

检查通过不能证明模型准确。服务未接通写“未接通”，没运行写“未运行及原因”；使用 [测试记录](../testing/README.md) 保留实际观察，失败重跑另记，不覆盖失败。

## 4. Commit、push，然后 PR 到 develop

确认检查的是本次暂存内容；若检查后又修改文件，再 `git add`、检查差异和受影响行为。以下仍对应自己的说明文档示例：

```sh
git commit -m "docs(web): record upload acceptance plan"
git push -u origin docs/web-123-yourhandle-upload-notes
```

后续在同一任务分支提交新 commit 后可直接 `git push`。在 GitHub 新建 PR，**base 选 `develop`，compare 选自己的任务分支**；关联 Issue，写实际变化、验证结果、证据和未完成项，请另一位成员 review。接口变化请算法/API 使用方参与。

不要直推 `main`/`develop`，不要自审代替另一人 review。处理反馈、查看 CI 并完成适用验收后再合并；CI 不替代浏览器检查和真实 API 联调。

## 5. 合并后同步，再开始下一个任务

确认 PR 已合并、自己的工作已提交后：

```sh
git fetch origin
git switch develop
git pull --ff-only origin develop
```

下个任务从这里新建另一条短分支；不继续向已合并的任务分支堆新功能。任务分支可在确认合并后清理，共享分支不删除。

## 6. 仅首轮或短时联调使用 team/web

这不是日常任务的默认起点。先与组员约定本轮 Issue 和负责人，首次建立本地 tracking 分支时：

```sh
git fetch origin
git switch --track -c team/web origin/team/web
git merge origin/develop
```

若本地已有 `team/web`，改用 `git switch team/web`，随后 `git pull --ff-only origin team/web`；再合入已 fetch 的 `origin/develop`。tracking 表示本地分支跟踪对应远端，不会自动同步。

在组分支正常 commit 后可 `git push origin team/web`，仍经 PR 到 `develop`；活跃期间同步 `develop`，本轮完成及时集成，不长期隔离成果。默认仍使用第 2 节的短任务分支。

## 7. 冲突时先保留工作

遇到冲突先 `git status` 看具体文件，找相关作者共同保留需要的两边改动，删除冲突标记、明确暂存解决后的文件，按 Git 提示完成合并并重跑适用检查。拿不准就停下求助，不用 `push --force`、`reset --hard` 或覆盖目录丢弃改动。

每周五导师会前链接本组真实 PR、测试和阻塞；轮值与其他约定见 [团队协作](../team-workflow.md)。
