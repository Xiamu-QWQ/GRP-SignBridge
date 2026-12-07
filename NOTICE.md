# 来源与贡献记录

本仓库服务于 Team202606 的 SignBridge GRP。既有网站来自本地 Git 提交 `6760d53`；本次仓库框架、模板、schema 和检查由 Codex 辅助建立，需由团队审阅、理解并按课程规则处理允许范围和披露，不能将未审阅内容或辅助产出冒充个人独立完成的工作。

此说明记录来源，不为课程内生成式 AI 的允许范围作批准判断。后续自研、改编、外部依赖及模型的作者/来源/版本/许可在相应文件或模块文档中维护，报告逐项解释主要组件归属。

| 内容 | 来源与许可 |
| --- | --- |
| 既有 Web 图片、字体、图标 | 见 [ASSETS](ASSETS.md)，字体许可全文随资源保存 |
| 最新Web与视频工作台 | 蓝色网站基于组员2026-11-07提交 `bf14af1` 的dist；本轮录制、裁剪、v2后端、模型长驻和测试由Codex辅助实现。浏览器录制使用标准MediaRecorder API；未复制第三方录制控件 |
| 组员环境与复现工具 | 2026-11-11新增setup/doctor/test:local脚本与安装指南，由Codex辅助实现；运行时获取固定上游源码和已登记的模型，不包含组长环境、凭据或私人视频。新克隆实测见 [WEB-003](docs/testing/WEB-003-team-reproduction.md) |
| ASL-20 项目词汇模型 | 动作编码按 [Uni-Sign 固定版本的视觉分支](https://github.com/ZechengLi19/Uni-Sign/blob/eed438bcb49e30405cd6ccdfcccca330c134e830/models.py) 适配，使用原作者发布的 WLASL ISLR 权重和 [WLASL](https://github.com/dxli94/WLASL) 公开数据的点位。团队自采训练、拒识和网页集成由 Codex 辅助实现。来源、范围及复现实验见 [项目词汇指南](docs/project-vocabulary.md)，本版推理基座和分类头经授权随私有代码库分发，见 [词汇资产清单](artifacts/vocabulary/manifest.json)。参与者影像和逐段点位留在仓外。 |
| 英文生成本机 2D ASL 动画 | [AndreaUnali/SignBridge 固定版本](https://github.com/AndreaUnali/SignBridge/tree/ea3dd5fd01af978622aad4a0747842a013b80c83) 提供动作插值与虚拟人绘制，MIT 全文随 [改编代码](recognition/vendor/andrea_signbridge/LICENSE) 保存。仓外 Pose 数据来自 WLASL。英文词条匹配、无界面 H.264 编码和网页/API 接入由 Codex 辅助实现。见 [DEC-004](docs/decisions/DEC-004-local-asl-avatar.md)。 |
| 英文词性分析 | [NLTK](https://github.com/nltk/nltk) 及其 [英文 Averaged Perceptron 词性模型](https://github.com/nltk/nltk_data/blob/gh-pages/packages/taggers/averaged_perceptron_tagger_eng.xml)。NLTK 通过 PyPI 安装，模型由安装脚本下载到仓外并校验 SHA-256。项目中的英文句型规则由 Codex 辅助实现。 |
| 根目录可读标签视频包 | 2026-11-08按用户要求整理在 [test_videoSample](test_videoSample/README.md)，只更改文件名，视频与固定How2Sign镜像字节相同；原文、哈希、许可与来源见清单。中文为辅助释义，样本不是独立准确率评估集 |
| Web/API运行依赖 | [FastAPI](https://github.com/fastapi/fastapi)、[Uvicorn](https://github.com/Kludex/uvicorn)、[python-multipart](https://github.com/Kludex/python-multipart)、[filelock](https://github.com/tox-dev/filelock)、[imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) 来自官方PyPI发行包；版本见api/requirements.txt。FFmpeg随该包分发，具体构建组件条款随发行物；这些组件不改变任务模型和数据各自授权 |
| 预测 schema、手写 fixture、管理模板 | 本次辅助搭建；不是模型结果、研究数据或真实会议 |
| `jsonschema` 测试工具 | python-jsonschema，MIT，固定版本见 requirements-dev.txt；未复制其实现源码 |
| CI Actions | GitHub 官方 actions，workflow 固定具体 commit，仍适用各自仓库许可 |
| 阶段A ASL推理适配 | 本仓代码由Codex辅助实现；计算模型、图结构和两项预处理函数运行时取自固定的官方Uni-Sign仓外checkout，未将其源码复制进本仓。模型CC BY-NC 4.0；官方代码具体授权仍需核实，不另行授予许可。详见 [复现说明](docs/stage-a-reproduction.md) |
| 阶段A公开样本与点位模型 | How2Sign原始标签及公开视频镜像，RTMW／YOLOX模型的来源、版本与哈希见 [资产清单](recognition/configs/stage-a-assets.json)；用户于2026-11-05要求将公开模型和三个样本存入 [仓内资产包](artifacts/stage-a/README.md)，二进制使用Git LFS。动态点位与参与者素材仍在仓外。数据／代码／权重条款分别适用 |
| 日常表达公开测试包 | 用户于2026-11-07要求放入 `data/`；16段How2Sign train公开视频来自固定revision的martinctl／VieSignLang镜像，官网重对齐英文与镜像逐字节核对，参考原文保持不变。来源、哈希、切片边界差异和覆盖缺口见 [测试包](data/public/how2sign-daily/README.md)；How2Sign署名及CC BY-NC 4.0继续适用 |
| 完整原片与上下文段落 | 用户随后要求用完整语句段落替代极短测试；7段完整公开ASL录制和8段直接提取的连续上下文见 [上下文包](data/public/how2sign-context/README.md)，保留官方英文、源时间、哈希和提取工具记录。How2Sign原作者署名及CC BY-NC 4.0继续适用，没有另授许可或上传参与者素材 |
| 未来数据集、模型或素材 | 使用前填入相应来源/许可记录，训练和展示权限分别确认 |

当前私有项目不附一份覆盖全部内容的开源 LICENSE。团队自研代码的授权由成员和课程要求确认；第三方许可不因本项目私有而失效。
