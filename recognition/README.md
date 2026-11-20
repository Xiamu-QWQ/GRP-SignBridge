# 核心算法工作区

新电脑运行完整Web/API与模型，使用 [组员安装指南](../docs/team-quickstart.md)：`npm run setup`、`npm run doctor`、`npm run test:local`。固定源码由准备脚本重建，不需要组长的本地路径或环境副本。

建分支、同步、提交及推送的具体操作见 [算法/API 组指南](../docs/groups/ai-api.md)。

已选定的算法执行基线为 RTMW＋Uni-Sign Pose 的 How2Sign ASL权重，面向连续视频到英文句子及约15秒级输出；完整设计见 [算法实施方案](../docs/algorithm-plan.md)。阶段A已实现并运行本地文件推理CLI，使用三个公开How2Sign训练样本，见 [代码流程图解](../docs/code-flow.md)、[复现说明](../docs/stage-a-reproduction.md) 和 [实际实验](../docs/experiments/EXP-001-asl-stage-a.md)。连续缓冲、模型适配和Web预测服务尚未实现，15秒目标未验收。公开模型及三个样本已按用户要求保存到 [artifacts/stage-a](../artifacts/stage-a/README.md)，二进制使用Git LFS。

第一轮优先复现一份 ASL句子翻译权重，再以少量真实连续短句验证；5–10词的孤立词实验可保留为对照。先与第二组核对 ASL动作、英文句义、视频／点位格式和划分。训练和预测必须复用相同预处理；保留时序，数据增强只用于训练。

用户要求的日常表达查询结果和16段公开测试视频见 [How2Sign测试包](../data/public/how2sign-daily/README.md)。CLI新增 `--sample-manifest` 和 `--limit`，逐文件校验身份并保留完整参考英文／原始split，参考不送给生成模型。只有3条候选存在完整原句，其余相关条目与缺口按清单解释。

用户随后要求改测完整语句上下文，优先使用 [完整原片与段落包](../data/public/how2sign-context/README.md)。该包明确要求全帧输入，命令使用 `--max-frames 1024 --max-new-tokens 256`，当前最大502帧，全部保留；忘记增加帧预算将报错。默认短片仍为256帧，上限扩展只用于这类有记录的上下文诊断，没有改变权重或训练模型。

建议后续组织为 preprocessing/、training/、evaluation/、inference/、configs/，按实现需要创建，不预先加入空类或假模型。实际入口、环境、命令和模型获取方式随实现 PR 更新。

每次实验保存代码 commit、dataset/split、模型 ID、配置/随机种子和 API 版本，使用 [实验模板](../docs/experiments/TEMPLATE.md)。仓内公开资产按锁定清单管理；参与者数据及衍生点位、运行缓存仍存放在获准的仓外位置。最终测试集不用于调参。

如果使用外部 API，先确认该用途下的数据传输、许可、版本和失败策略，再接适配层；不能把供应商返回的 fluent 文本直接当作已验证的 ASL 翻译能力。
