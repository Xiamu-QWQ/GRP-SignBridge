# SignBridge 项目文档

先看 [项目入口](../README.md) 和 [参与开发](../CONTRIBUTING.md)。连续美国手语 ASL 到文字的规划见算法实施方案；原孤立词文档及 v0.1 契约仍作为基线。所有状态按实际实现更新。

| 需要做什么 | 入口 |
| --- | --- |
| 组员新电脑从GitHub运行完整前后端与模型 | [完整安装与自检](team-quickstart.md)、[独立环境复现记录](testing/WEB-003-team-reproduction.md) |
| 查看里程碑和首轮任务 | [项目计划](project-plan.md) |
| 实现连续ASL视频到文字及15秒级输出 | [算法实施方案](algorithm-plan.md)、[路线与跨组影响](decisions/DEC-001-continuous-asl-route.md) |
| 运行阶段A ASL文件推理与查看实测结果 | [复现说明](stage-a-reproduction.md)、[EXP-001](experiments/EXP-001-asl-stage-a.md) |
| 理解视频、数据处理、模型与输出对应的代码 | [主流程图解](code-flow.md)、[仓内公开模型与视频](../artifacts/stage-a/README.md) |
| 新成员 clone、建分支、push/pull | [三组开工指南](groups/README.md) |
| 领取任务、选择分支和交付 | [团队协作](team-workflow.md) |
| 了解成员与待确认职责 | [团队名单](team-roster.md) |
| 确定功能与验收 | [需求表](requirements.md) |
| 理解整个仓库目录、文件职责与模块衔接 | [全仓代码架构](architecture.md) |
| 运行视频导入、摄像头录制、人工裁剪与真实翻译 | [Web工作台](web-video-workflow.md)、[联调实测](testing/WEB-001-video-workflow.md) |
| 接入视频预测 | [v2文字接口](video-translation-api.md)、[原v0.1标签草案](api-contract.md) |
| 准备、核验及版本化数据 | [数据说明](../data/README.md)、[数据治理](data-governance.md) |
| 建立日常ASL自采训练集 | [详细建库方案](dataset-plan.md)、[30条表达及标注模板](../data/continuous/README.md) |
| 运行How2Sign日常表达测试 | [16段公开视频、原文及测试命令](../data/public/how2sign-daily/README.md) |
| 测试包含完整语句的上下文段落 | [7段完整原片、8个连续段落和完整英文](../data/public/how2sign-context/README.md) |
| 分析16段运行中的模型与切片问题 | [逐条错误分析](experiments/EXP-003-how2sign-daily-error-analysis.md) |
| 对比完整8段结果及下一步优化 | [完整段落复核、单句对照与自采验证](experiments/EXP-005-context-full-review.md) |
| 理解Uni-Sign并规划摄像头低延迟翻译 | [当前源码核查、可复用模块与持续处理设计](unisign-realtime-review.md) |
| 保存测试用例和运行结果 | [测试记录](testing/README.md) |
| 记录模型或 API 实验 | [实验记录](experiments/README.md) |
| 准备导师会 | [会议记录](meetings/README.md) |
| 留下关键选择的理由 | [决策记录](decisions/README.md) |
| 编写课程报告 | [报告工作区](reports/README.md)、[评分证据](assessment-evidence.md) |
| 检查仓库设置和待办 | [管理状态](repository-admin.md) |

每份内容只有一个主要维护入口。Issue、PR、实验、测试和会议记录用链接关联，不重复抄写。草稿、未核验、模拟示例和真实结果要区分；模板不是已发生的记录。
