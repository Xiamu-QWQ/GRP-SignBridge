# Uni-Sign摄像头连续翻译复用评估

核查日期：2026-11-07。官方当前main仍为 `eed438bcb49e30405cd6ccdfcccca330c134e830`，最后代码提交日期2026-02-11，与本项目已固定的外部checkout一致。本次通过GitHub API重新核对HEAD后阅读该版本的README、数据和模型代码、推理示例、rtmlib摄像头与跟踪代码；没有运行摄像头或声称完成实时翻译。

结论：Uni-Sign适合作为本项目的ASL视觉到英文模型基础，本项目已经在复用它；它提供摄像头姿态层的参考和可运行的片段翻译模型。要实现用户展示视频里的连续字幕效果，仍需实现持续采集、目标人物管理、点位缓存、完整句界、持久推理调度及草稿／最终字幕更新。接上摄像头不自动解决原来已观察到的语义错误。

## 项目提供什么

[论文](https://arxiv.org/abs/2501.15187)提出统一的手语理解预训练框架，将下游任务统一为生成式手语翻译形式，并提出姿态／RGB融合和按分数采样。论文还引入CSL-News预训练数据。具体任务需要对应数据和权重；本项目持续采用How2Sign ASL任务权重，不把不同手语混为一种语言，也不凭论文方法推断某个checkpoint全部训练历史。

[官方README](https://github.com/ZechengLi19/Uni-Sign/blob/eed438bcb49e30405cd6ccdfcccca330c134e830/README.md)给出三个训练阶段：姿态预训练、RGB与姿态预训练、下游微调；另公开How2Sign／OpenASL pose-only模型。公开脚本的CSL任务示例和多GPU配置不能直接当成本组ASL单卡方案，优先复用已取得的How2Sign权重。

核心数据路径为：

```mermaid
flowchart LR
    A[视频帧] --> B[YOLOX找人和RTMW全身133点]
    B --> C[原始点位预处理和四组选择]
    C --> D[身体9点 左手21点 右手21点 面部18点]
    D --> E[空间图卷积和时间图卷积]
    E --> F[四路特征1024维 投影768维]
    F --> G[mT5生成英文tokens]
    G --> H[解码英文]
```

这里133点是抽取格式，送入模型的是四组选择后的序列；每点第三个值是置信度，不是三维深度。身体尺度、双手相对手腕和面部相对锚点必须复用。[datasets.py](https://github.com/ZechengLi19/Uni-Sign/blob/eed438bcb49e30405cd6ccdfcccca330c134e830/datasets.py#L18-L105)定义预处理，[models.py](https://github.com/ZechengLi19/Uni-Sign/blob/eed438bcb49e30405cd6ccdfcccca330c134e830/models.py#L75-L140)定义四部位、图卷积、投影和mT5。

可选RGB分支利用手部RGB支持帧和姿态进行融合，能作为今后手形等误差的研究方向。当前How2Sign pose-only权重没有启用这套分支，不能只打开 `rgb_support` 就假定严格兼容或已提升；需要对应参数、训练及独立评估。

## 两种演示的实际区别

| 代码 | 实际行为 | 对本组的参考价值 |
| --- | --- | --- |
| [wholebody_demo.py](https://github.com/ZechengLi19/Uni-Sign/blob/eed438bcb49e30405cd6ccdfcccca330c134e830/demo/rtmlib-main/wholebody_demo.py#L9-L50) | `VideoCapture(0)`，逐帧估计并画骨架 | 摄像头姿态预览、检测频率和循环结构可参考；没有文字翻译 |
| [online_inference.py](https://github.com/ZechengLi19/Uni-Sign/blob/eed438bcb49e30405cd6ccdfcccca330c134e830/demo/online_inference.py#L17-L104) | 读视频直到EOF，全部帧放入列表，然后提点位、构建一个样本、加载模型并生成一次文字 | 复用短片段翻译核心；不能直接当持续字幕服务 |
| [S2T_Dataset_online](https://github.com/ZechengLi19/Uni-Sign/blob/eed438bcb49e30405cd6ccdfcccca330c134e830/datasets.py#L606-L665) | 数据集长度1，超出max_length时在整段内随机采样 | 说明演示的输入单位是已有片段，缺少自动句界和持续会话 |

将翻译演示的文件路径简单改为摄像头0，读取循环会持续等待摄像头停止，不能由此得到边拍边译；传入字符串 `"0"` 还不是OpenCV设备编号0。逐帧摄像头循环应与翻译调度分开。

时序图卷积使用对称padding，mT5编码器也对当前片段编码；[STGCN实现](https://github.com/ZechengLi19/Uni-Sign/blob/eed438bcb49e30405cd6ccdfcccca330c134e830/stgcn_layers/stgcn_block.py#L53-L110)并非现成的只看过去帧、可持续保留隐藏状态的流式编码器。可以对截至当前的短缓存反复生成草稿，后续帧到来时修订；不能将此等同于模型已经具备稳定的逐手势增量翻译能力。

## 可直接复用与需要适配的模块

| 上游模块 | 已有用途 | 摄像头阶段的工作 |
| --- | --- | --- |
| rtmlib Wholebody及本地ONNX | 本项目已固定检测／姿态权重并离线执行 | 改为服务启动时加载一次、逐帧处理并保留时间戳 |
| PoseTracker的检测频率和ROI复用 | 示例可每若干帧重做人检测，期间继续跑姿态 | 作为优化候选做吞吐及遮挡／离开／回归测试，不丢掉手语动作帧 |
| load_part_kp／crop_scale | 本项目运行时复用官方预处理 | 缓存原始点位，按完整候选片段重新预处理，保持训练一致 |
| Uni_Sign及How2Sign checkpoint | 已有ASL片段到英文能力 | 长驻worker复用；验证完整简单句，避免每个窗口新建模型 |
| mT5 generate | 当前生成候选英文 | 保存片段时间范围、revision、draft/final；测量beam／输出上限对语义和时间的影响 |
| 可选RGB融合和训练代码 | 当前未用于ASL pose-only运行 | 数据和误差足够后再研究匹配权重及小规模适配 |
| 现有SignBridge studio.js | 摄像头本地预览、对话与导出界面 | 新增受控采集、后端传输、真实候选／修订和失败状态；目前未接算法 |

PoseTracker复用要做代码复查。[其调用](https://github.com/ZechengLi19/Uni-Sign/blob/eed438bcb49e30405cd6ccdfcccca330c134e830/demo/rtmlib-main/rtmlib/tools/solution/pose_tracker.py#L176-L221)可以降低人检测频率、每帧仍提姿态，但重排逻辑直接以track ID索引当前数组，人员离开／回归时特别需要测试。摄像头demo默认使用较重的performance组合，并写有 `kpt_thr=4`；不能按原样假定适合本机速度和0–1附近的置信度量纲。本项目已固定的lightweight模型与可视化阈值应单独验证复用。

当前默认数据任务为CSL_Daily，How2Sign路径在config.py仍有WLASL占位，官方demo还硬编码CUDA／bfloat16。我们现有适配器已经明确How2Sign、CPU／MPS及float32并锁定本地模型，这些适配应保留。官方forward还会计算训练loss；将来若拆出纯特征编码以节省推理开销，须先做同输入生成一致性对照。

## 建议的持续处理框架

```mermaid
flowchart LR
    A[摄像头帧和客户端时间戳] --> B[固定目标签者和逐帧RTMW]
    B --> C[按时间保存点位缓存]
    C --> D[完整短句和候选边界]
    D --> E[长驻Uni-Sign与mT5 worker]
    E --> F[带片段ID的草稿及最终稿]
    F --> G[现有工作台修订显示]
```

1. **采集与点位分开。** 摄像头预览保持流畅，后台记录真实帧时间；保持单个目标签者，不能在多人间按检测顺序切换。预览镜像与模型输入方向分开处理。
2. **只提取一次点位。** 每帧进入点位缓存，重新翻译候选时复用缓存，不重复解码和提点位。保留足够前后动作，边界取自自然表达及已验证信号，不机械截一秒。
3. **逐句为主，段落靠组合。** 完整短句优先形成最终输出，多句按时间组合。当前单句对照的改善及否定残留问题见 [EXP-005](experiments/EXP-005-context-full-review.md)；自动句界尚未实现。
4. **草稿可修订。** 若要模仿展示视频的渐进字幕，可以每约1–2秒对当前片段试作一次草稿；新结果替换同一segment_id的旧revision。最终稿等完整语义／句界，不按相同单词简单删除真实重复。
5. **有界调度。** 每会话只保留必要的待处理翻译任务，合并过时草稿请求，但完整未提交的动作缓存不因此丢失。持续记录积压，不允许队列越跑越长。
6. **质量门控。** 无人、多人、关键手部丢失和输入不足须返回明确状态。静止手形也可能有意义，低运动量或高生成概率都不能直接当成正确／无手语判据。

建议未来模块为 `recognition/streaming/capture.py`、`pose_worker.py`、`segmenter.py`、`session.py`，在现有模型适配器外添加持久worker和会话服务。它们是设计边界，尚未创建为可用服务，也不更改当前v0.1标签契约；跨组连续协议继续按 [DEC-001](decisions/DEC-001-continuous-asl-route.md) 复核。

## 延迟目标与现有证据

此前约15秒作为首轮短句输出目标。用户本次希望进一步接近连续低延迟展示效果，可分两步实验：先把目标定在短句结束后约1–3秒给最终文字，再研究每1–2秒修订草稿。这些数字是建议的验收／调试目标，不是当前已实现性能，也不表示动作开始后1秒就能可靠知道整句。

当前M4 CPU的8段文件运行中，2445帧的解码／点位提取用了232.878秒，平均约10.5帧/秒；输入素材约24fps。同速持续输入会有积压，单接摄像头无法消除。约90.2%的处理时间在点位层，模型已在同进程加载复用。先分别profile检测和姿态，再实验检测频率／ROI、合适硬件后端和必要的帧率策略；所有加速都同时测语义，不能靠漏掉关键手势达标。Mac上的姿态加速支持须另测，不因mT5能用MPS就假定ONNX点位也已使用Apple GPU。

验收分别记录首个草稿延迟、句尾到最终稿延迟、持续输入吞吐与积压、字幕改写次数、否定／人称／核心词正确性及无手语误生成。先用同速回放、只允许当前和过去帧，验证因果和队列，再接真实摄像头。本次没有打开摄像头、编造FPS或宣称15秒／更低延迟达标。

## 推荐实施顺序

先保留现有ASL模型，完成经语言复核的10条完整日常短句基线；随后实现同速回放＋持续点位缓存＋人工句界worker，验证稳态吞吐；再做自动边界、草稿修订、摄像头和工作台接入。域差异稳定出现时，按数据划分进行投影层及mT5 LoRA适配。准确率和流式体验分别验收，不用流畅字幕掩盖错误句义。

用户早先B站展示只作为交互目标，未核实其后台就是Uni-Sign；本报告不作该归属推断。当前GitHub API给出的Uni-Sign根许可为空，rtmlib子目录另有Apache 2.0，模型／数据也各有条款；延续NOTICE中的逐项来源和许可记录，不将公开可读推断为整个工程可任意商业再授权。
