# 三组开工指南

团队共用一个仓库 `Xiamu-QWQ/GRP-SignBridge`。所有协作者获得相同的全仓库写入权限，不按小组限制文件夹或分支，也不在此分配个人组别。各组自行决定任务负责人和复核人。

| 方向 | 指南 | 现有工作区 | 三组入口分支 |
| --- | --- | --- | --- |
| Web 前后端 | [Web 开工](web.md) | `dist/`、`server.mjs`；与第三组共同确认 `api/` | `team/web` |
| 数据集与采集 | [数据开工](data.md) | `data/` 规范、词表、清单、划分；实际视频在批准存储 | `team/data` |
| 核心算法与 API | [算法/API 开工](ai-api.md) | `recognition/`、`api/`、`contracts/` | `team/ai-api` |

`team/*` 是三组第一次熟悉项目或短时联调的入口，不是三个独立仓库。日常推荐每个人从最新 `develop` 建自己的短任务分支，完成后 PR 回 `develop`，阶段发布再由 `develop` 进入 `main`。

## 新成员先完成

1. 使用收到邀请的 GitHub 账号接受邀请。未接受前，私有仓库可能显示 404；不要重复创建同名仓库。
2. 用 GitHub 自己的登录方式完成 Git 认证。HTTPS 不使用账号密码，按 GitHub CLI/Git Credential Manager 的登录流程，或使用自己的 SSH key；不共享令牌。
3. 克隆：

   ```sh
   git clone https://github.com/Xiamu-QWQ/GRP-SignBridge.git
   cd GRP-SignBridge
   git fetch origin
   git switch develop
   git pull --ff-only origin develop
   ```

4. 阅读自己的方向指南，从 Issue 领取小任务。每个人使用不同的分支名，例如 `feat/7-video-upload-dxo0O`；不要覆盖别人正在使用的任务分支。
5. 如果只想先进入三组入口，在本地不存在该分支时使用 `git switch --track origin/team/web`，数据和算法组分别替换为 `origin/team/data`、`origin/team/ai-api`。本地已有时使用 `git switch team/web` 等对应命令。

## 每次提交前

先 `git status`，再暂存这次任务的明确文件，用 `git diff --cached` 复查，运行适用检查，然后 commit 和 `git push -u origin 自己的分支名`。不要把 `git add .` 当默认操作，也不要把参与者影像、模型权重或环境密钥一并推送。

`git pull --ff-only` 失败表示需要处理历史分叉，不是让你加 `--force`。先保留本地改动并检查状态，与同伴确认后正常 merge；不要用 `reset --hard` 或覆盖文件来清空他人工作。详细命令见各组指南。

所有协作者都能创建任务、分支、提交 PR 和互相 review。个人账号仓库仍只有一位所有者；共同开发写入权限不包含删除仓库或转移所有权。当前私有仓库没有付费方案支持的服务器端强制分支保护，因此仍须遵守 review 和 CI 约定，见 [管理状态](../repository-admin.md)。
