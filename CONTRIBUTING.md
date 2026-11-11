# 参与 SignBridge 开发

三组分别负责 Web 前后端、数据集、算法/API。每组维护自己的实现、说明和验证；接口改动由使用方共同复核。完整约定见 [协作说明](docs/team-workflow.md)。

新成员可直接使用 [三组开工指南](docs/groups/README.md)：包含首次 clone、切换分支、日常 pull、明确暂存、commit、push 和 PR 示例。所有协作者获得相同的全仓库写权限，小组不构成访问限制。

## 首次使用

```sh
git clone https://github.com/Xiamu-QWQ/GRP-SignBridge.git
cd GRP-SignBridge
git switch feat/asl-web-video-workflow
```

私有仓库需要被邀请后才能访问。每人使用自己的 GitHub 账号和真实的提交身份，不共用凭据。

ASL功能分支包含Git LFS管理的公开模型与视频，完整资产约2.65GB；运行算法前安装Git LFS并执行 `git lfs install`、`git lfs pull`。只查看代码时可用 `GIT_LFS_SKIP_SMUDGE=1 git clone ...` 跳过大文件，推理前再下载所需资产；指针文本不能代替模型或视频。运行环境和官方源码准备见 [阶段A说明](docs/stage-a-reproduction.md)。

组员要使用当前完整功能，先按 [新电脑运行指南](docs/team-quickstart.md) 执行 `npm run setup`。日常使用 `npm run studio`；模型/API代码与Git LFS资源都在完整功能分支内。后续新开发任务仍按分支约定从develop建支或经review集成。

运行完整工作台需要 Node.js 22（最低 20）和已准备的阶段A模型环境，先按 [视频工作台说明](docs/web-video-workflow.md) 安装 API 依赖：

```sh
npm run studio
```

打开终端给出的 localhost 地址。仅预览静态网页用 `npm run web`，不需要模型环境或 npm 依赖；开发 API 或模型前先阅读 [API 边界](api/README.md) 和 [算法边界](recognition/README.md)。

契约检查使用 Python 3.12（兼容 3.11+）：

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

Windows 的虚拟环境激活命令为 `.venv\Scripts\Activate.ps1`。

## 一次小任务

1. 建立 Issue，填写主责小组、一个具体负责人、交付物、验收方式和依赖；日期由实际执行者确认。
2. 从最新 `develop` 建短分支：

   ```sh
   git switch develop
   git pull --ff-only origin develop
   git switch -c feat/12-video-upload
   ```

3. 提交实现、必要说明及实际检查。一次 commit 说明一件事，例如 `feat(web): add video selection`。
4. 先检查将提交的内容：

   ```sh
   git add <本次任务的明确文件>
   git diff --cached --stat
   python3 scripts/check_repository.py
   ```

5. 提交并推送任务分支，开 PR 到 `develop`，关联 Issue，填写模板并请另一位组员 review。不要在命令中直接照抄尖括号占位符。
6. 实际验收后合并；需要补做的事项另开 Issue。阶段发布由 `develop` 开 PR 到 `main`。

`team/web`、`team/data`、`team/ai-api` 已作为三组初始入口；适合首轮小任务和短时联调，使用方法及同步规则见 [分支约定](docs/team-workflow.md#分支约定)。组分支不代表该组的成果已经完成。

## 本地检查与 CI

```sh
npm run check
npm test
python3 scripts/check_repository.py
python3 -m unittest discover -s tests/repository -v
python3 -m unittest discover -s tests/contracts -v
```

- Web checks：现有页面资源、语法、输入和导出逻辑。
- Repository checks：索引中的文件、文档链接及常见误提交问题；不能替代人工审查。
- Contract checks：接口 schema 和明确标注的示例/反例；不代表真实 API 已实现或模型已测试。

本地仓库检查读取 Git 索引；检查新文件前需先暂存预期文件。CI 在 checkout 后检查已提交版本。

## 完成条件

- 符合 Issue 的验收条件，未完成部分明确列出。
- 相关需求、API、数据或运行说明与实现一致。
- 适用检查完成，结果和失败证据可追溯；未运行写明原因。
- 涉及数据/模型的运行记录包含代码、数据划分、模型、配置和 API 版本。
- 至少一位其他组员复核；接口改动请使用方参与。
- 不包含参与者影像、身份记录和凭据。用户授权的公开资产限于 `artifacts/stage-a/`、`data/public/how2sign-daily/`、`data/public/how2sign-context/`、根目录 `test_videoSample/`，二进制通过各自清单的Git LFS和锁定哈希检查；其他研究材料仍按数据规范保存。

平台强制分支保护的实际状态见 [管理状态](docs/repository-admin.md)。CI 通过不等于功能、语言准确性、研究伦理或课程验收全部通过。
