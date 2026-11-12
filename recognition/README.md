# 核心算法工作区

新电脑运行完整Web/API与模型，使用 [组员安装指南](../docs/team-quickstart.md)：`npm run setup`、`npm run doctor`、`npm run test:local`。固定源码由准备脚本重建，不需要组长的本地路径或环境副本。

建分支、同步、提交及推送的具体操作见 [算法/API 组指南](../docs/groups/ai-api.md)。

现有网页通过同一入口识别完整 ASL 视频。明确匹配时返回词汇英文，其余输入使用 How2Sign 句子模型。词汇训练、私有分类头安装、按录制者开发验证与留出结果见 [项目词汇指南](../docs/project-vocabulary.md)。句子路线和原始文件 CLI 见 [算法实施方案](../docs/algorithm-plan.md)、[代码流程图解](../docs/code-flow.md)、[复现说明](../docs/stage-a-reproduction.md) 和 [实际实验](../docs/experiments/EXP-001-asl-stage-a.md)。在线连续缓冲与自动断句尚待实现。公开 Stage-A 资产和三个样本在 [artifacts/stage-a](../artifacts/stage-a/README.md)。

第一轮优先复现一份 ASL句子翻译权重，再以少量真实连续短句验证；5–10词的孤立词实验可保留为对照。先与第二组核对 ASL动作、英文句义、视频／点位格式和划分。训练和预测必须复用相同预处理；保留时序，数据增强只用于训练。

用户要求的日常表达查询结果和16段公开测试视频见 [How2Sign测试包](../data/public/how2sign-daily/README.md)。CLI新增 `--sample-manifest` 和 `--limit`，逐文件校验身份并保留完整参考英文／原始split，参考不送给生成模型。只有3条候选存在完整原句，其余相关条目与缺口按清单解释。

用户随后要求改测完整语句上下文，优先使用 [完整原片与段落包](../data/public/how2sign-context/README.md)。该包明确要求全帧输入，命令使用 `--max-frames 1024 --max-new-tokens 256`，当前最大502帧，全部保留；忘记增加帧预算将报错。默认短片仍为256帧，上限扩展只用于这类有记录的上下文诊断，没有改变权重或训练模型。

建议后续组织为 preprocessing/、training/、evaluation/、inference/、configs/，按实现需要创建，不预先加入空类或假模型。实际入口、环境、命令和模型获取方式随实现 PR 更新。

每次实验保存代码 commit、dataset/split、模型 ID、配置/随机种子和 API 版本，使用 [实验模板](../docs/experiments/TEMPLATE.md)。仓内公开资产按锁定清单管理；参与者数据及衍生点位、运行缓存仍存放在获准的仓外位置。最终测试集不用于调参。

如果使用外部 API，先确认该用途下的数据传输、许可、版本和失败策略，再接适配层；不能把供应商返回的 fluent 文本直接当作已验证的 ASL 翻译能力。
