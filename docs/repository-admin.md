# 仓库管理状态与维护

仓库：<https://github.com/Xiamu-QWQ/GRP-SignBridge>，私有，当前由 `Xiamu-QWQ` 管理。此文件记录平台能力和协作约定；最终状态以 GitHub 页面及 API 为准。

## 分支与合并

`main` 为稳定发布，`develop` 为日常集成；`team/web`、`team/data`、`team/ai-api` 是三组初始分支。功能 PR 默认目标 `develop`；发布 PR 从 `develop` 到 `main`。初始化提交建立完整框架，不表示各模块已完成。

团队要求另一人 review、通过检查、解决反馈后合并；禁止强推和删除共享分支。可使用 squash 合并短功能分支；从 `develop` 发布到 `main` 使用普通 merge，保留两个长期分支的祖先关系。自动删除分支关闭，避免误删 `develop` 或 `team/*`；任务分支在合并后手动清理。

## 分支保护的实际限制

2026-10-30 配置私有仓库分支保护时，GitHub 返回 HTTP 403：当前账号需 GitHub Pro 或其他支持私有保护的方案。没有自动升级，也没有把仓库改为公开。

因此，**PR review、禁止直接推送 main/develop、必须 CI 通过目前是团队规则，尚无服务器端分支保护强制执行**。CI 可以报告失败，但不能在此账号方案下阻止管理员或写入者绕过。不要把 CODEOWNERS 和 workflow 文件的存在描述成保护已生效。

`.github/branch-protection.json` 保存希望用于 `main`/`develop` 的设置。账号支持该功能后，在网页或 REST API 应用它，并读回验证；要求 `Web checks`、`Repository checks`、`Contract checks`，一位其他成员 review、解决讨论、禁止强推与删除。实际成员加入前，不能伪造他人的批准来完成 review。

## 仓库维护

- 使用 Issues 和六个 Milestones 组织工作；不填造时间和进度，不自动指派尚未确认的成员。
- Actions 只执行本地静态/仓库/契约检查，不训练模型，不接外部识别 API，不发布网站，不使用研究视频。
- 工作流令牌只读，checkout 不保留凭据；第三方 Action 固定到经核对的提交。
- 每次正式提交或演示打版本 tag，并记录代码、数据和模型对应关系。GitHub 仓库不代替 Moodle 正式交付。
- 原始数据与签署材料按批准方式备份及撤回，不依赖删除 Git 工作区来销毁历史。
- 收到可确认账号后逐一邀请；当前邀请情况见成员账号记录。所有协作者同等写入，各组自行选择任务和复核人。仓库保持私有，不自行公开课程、研究数据或源码许可。

仓库未授予一份涵盖所有内容的开源许可证。团队代码的授权由成员/课程确认；字体及其他第三方材料仍适用各自许可，见 [来源记录](../ASSETS.md)。
