# 来源与贡献记录

本仓库服务于 Team202606 的 SignBridge GRP。既有网站来自本地 Git 提交 `6760d53`；本次仓库框架、模板、schema 和检查由 Codex 辅助建立，需由团队审阅、理解并按课程规则处理允许范围和披露，不能将未审阅内容或辅助产出冒充个人独立完成的工作。

此说明记录来源，不为课程内生成式 AI 的允许范围作批准判断。后续自研、改编、外部依赖及模型的作者/来源/版本/许可在相应文件或模块文档中维护，报告逐项解释主要组件归属。

| 内容 | 来源与许可 |
| --- | --- |
| 既有 Web 图片、字体、图标 | 见 [ASSETS](ASSETS.md)，字体许可全文随资源保存 |
| 预测 schema、手写 fixture、管理模板 | 本次辅助搭建；不是模型结果、研究数据或真实会议 |
| `jsonschema` 测试工具 | python-jsonschema，MIT，固定版本见 requirements-dev.txt；未复制其实现源码 |
| CI Actions | GitHub 官方 actions，workflow 固定具体 commit，仍适用各自仓库许可 |
| 阶段A ASL推理适配 | 本仓代码由Codex辅助实现；计算模型、图结构和两项预处理函数运行时取自固定的官方Uni-Sign仓外checkout，未将其源码复制进本仓。模型CC BY-NC 4.0；官方代码具体授权仍需核实，不另行授予许可。详见 [复现说明](docs/stage-a-reproduction.md) |
| 阶段A公开样本与点位模型 | How2Sign原始标签及公开视频镜像，RTMW／YOLOX模型的来源、版本与哈希见 [资产清单](recognition/configs/stage-a-assets.json)；用户于2026-11-05要求将公开模型和三个样本存入 [仓内资产包](artifacts/stage-a/README.md)，二进制使用Git LFS。动态点位与参与者素材仍在仓外。数据／代码／权重条款分别适用 |
| 日常表达公开测试包 | 用户于2026-11-07要求放入 `data/`；16段How2Sign train公开视频来自固定revision的martinctl／VieSignLang镜像，官网重对齐英文与镜像逐字节核对，参考原文保持不变。来源、哈希、切片边界差异和覆盖缺口见 [测试包](data/public/how2sign-daily/README.md)；How2Sign署名及CC BY-NC 4.0继续适用 |
| 完整原片与上下文段落 | 用户随后要求用完整语句段落替代极短测试；7段完整公开ASL录制和8段直接提取的连续上下文见 [上下文包](data/public/how2sign-context/README.md)，保留官方英文、源时间、哈希和提取工具记录。How2Sign原作者署名及CC BY-NC 4.0继续适用，没有另授许可或上传参与者素材 |
| 未来数据集、模型或素材 | 使用前填入相应来源/许可记录，训练和展示权限分别确认 |

当前私有项目不附一份覆盖全部内容的开源 LICENSE。团队自研代码的授权由成员和课程要求确认；第三方许可不因本项目私有而失效。
