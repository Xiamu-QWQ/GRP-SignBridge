# 项目词汇识别 · ASL-20

在仓库运行 `npm run studio`。导入公开片段或自己的录像，点 **Translate video** 获取英文。使用摄像头时先预览，点击 **Start recording**，倒计时后做手语，保存、裁剪并提交。展开 **Project expressions** 可查看已安装的项目词表。识别结果可编辑后加入对话。[打开视频工作台](http://127.0.0.1:4174/#/studio)

## 模型与数据

每段输入表达一个项目词或固定意思，类别由稳定词条 ID 映射到采集组的英文提示。视频先经与训练一致的裁剪、RTMW 133 点提取和四部位预处理。词汇分支加载作者的 [Uni-Sign WLASL Pose ISLR](https://huggingface.co/ZechengLi19/Uni-Sign/blob/eab251b7fe7e8521afc0e67be98add670ea40a0d/wlasl_pose_only_islr.pth)，使用四部位图卷积及其时间特征。全片均值、85% 分位数和前后半段均值组成 3,072 维特征。编码器固定，20 类线性分类头以按类别、来源均衡的岭回归拟合。拒识同时检查第一与第二候选分差、与预测类中心的余弦相似度。这两个量没有概率含义。

本版分类头用 **80 段自采训练录像和 64 条 WLASL train 点位**。公开词条为 Hello、Thank you、Sorry、Please、Drink，按上游标签与项目英文精确匹配。这些映射还没有接受独立的 ASL 变体审查。其他 15 项依靠项目训练录像学习。WLASL 上游权重用于全部类别的特征提取。

网页与默认 API 先检查完整片段的词汇匹配。分类头接受，且首选分差达到 0.25 或与首选类中心的相似度达到 0.55 时，返回该表达。其他有效片段用同一次提取的完整关键点生成 How2Sign 英文。新电脑仅安装句子模型时可直接使用句子翻译。单个词表外动作也可能得到句子模型的预测，需要复核其意思。

自动选择的两条界限取自开发数据。对 80 段按录制者互换的开发预测、51 段 WLASL 开发集词表外动作和 17 段另有上下文的 How2Sign 片段，分别取原分类头接受的错误候选在两项分数上的最大值，向上取到下一个 0.025 刻度。17 段来自 11 个源视频，均与根目录 14 段演示录像的源视频分开。该开发集有 52/80 段直接给出正确项目表达，其余转入句子模型。此数是开发时直接选词的数量。

**统一入口实测（API v2.2.0）。** 固定以上界限后，将 40 段原录制者的第 3 次录像与 14 段 How2Sign 公开演示录像打乱，通过同一接口上传原始 MP4。每次使用文件名 `camera.mp4`，省略 `mode`，共保留 5,259/5,259 帧。40 段自采录像全部输出目标英文。14 段公开录像都输出了句子模型的结果，其中 10 段与原句用词一致（忽略大小写和标点），1 段保留了原意，3 段有明显语义偏差。例如 `Can you show us some sit-ups, please?` 被译成陈述句，发问和人称有误。单独重跑句子模型时，正确的 `Thank you very much.` 和误译的 `Let's go over there.` 两例都逐字复现了自动输出。公开演示录像来自上游 train。另在 33 段 WLASL 词表外测试点位上，4 段直接被误选为项目词，其余会进入句子模型。

在 M4 CPU 热服务上，自采片段从提交到得到文字的中位时间为 10.67 秒，公开片段为 7.96 秒。混合批次 50/54 段在 15 秒内返回，最慢 25.87 秒，期间另有浏览器和对照测试共用队列。浏览器使用同一 **Translate video** 按钮依次得到 `Thank you very much.` 和自采的 `I don't understand`，两条均能加入对话。

团队发布使用私有仓库的 [模型清单](../artifacts/vocabulary/manifest.json)。`npm run setup` 通过 Git LFS 获取 WLASL 基座（1.19 GB）与组内已经训练的分类头（468 KiB），逐份核对 SHA256，然后安装到工作台使用的运行目录。训练数据和参与者视频留在仓外。

已经打开旧服务的组员请先在其启动终端按 Ctrl+C，在本分支运行：

```sh
git pull --ff-only
npm run setup
npm run studio
```

保留原端口配置（例如 4175）。在该端口打开 `/api/v2/status`，检查 `vocabulary.available` 为 true、20 条标签及 `vocabulary.revision` 为 `6c3bd3e109053609f59d22cd932dbd48f159a5ae2fed6ac8d056115b4323c076`。使用自定义运行位置时，安装及启动使用同一 `SIGNBRIDGE_RUNTIME`。重新执行 setup 会启用团队发布的权重，如果目标目录里已有不同的分类头，会先保存为 `previous-<SHA256>.npz`。

## 复现训练与留出评估

训练命令接受算法组的受限目录。里面的 `video-index.csv` 使用 `clip_id,participant_code,word_id,take_id,intended_label,sha256,decoded_frames`，每个 `poses/<clip_id去扩展名>.npz` 保存 `keypoints,scores,timestamps_ms`。自采缓存来自本项目同一套网页归一化、RTMW 和完整帧配置。此版本的划分器专门检查 2 个录制者编号 × 20 类 × 3 次录制。扩充规模时应创建新划分并保留原评估。

```sh
python -m recognition.train_vocabulary prepare --include-poses
python -m recognition.train_vocabulary train --samples "/path/to/private/samples" --output "/path/to/private/new-run"
python -m recognition.train_vocabulary evaluate --samples "/path/to/private/samples" --output "/path/to/private/new-run"
```

训练先登记所有源片、点位哈希和划分。每词的前两次录制共 80 段用于开发，按录制者编号互换训练/验证。以逐折首选正确数比较“只用自采”和“混合公开训练样本”，并用折外预测与 51 段 WLASL 开发集词表外动作选拒识阈值。模型和阈值写入 `locked-model.json` 后，独立评估命令才读取第三次录制的 40 段特征及另外 33 段公开词表外点位。所有私有逐段结果、分组文件和模型都保存在仓外。

| 2026-11-12 原词级模型实验（显式词级推理） | 结果 |
| --- | --- |
| 录制者互换的开发验证，只用自采 / 混合训练 | 首选 72/80 / **74/80**，选择混合模型 |
| 同一开发验证应用最终拒识阈值 | 74/80 给出文字，其中 69 段正确、5 段错误，另 6 段拒识；开发数据参与选型和阈值选择 |
| 两位已见录制者，各词第 3 次录制 | **40/40** 给出正确英文，每类 2 段；本版拟合、选型和定阈值均未使用这 40 段 |
| 16 个词表外 ASL 词，公开 test 的 33 段 | 22 段拒识，11 段误接收；这些词与校准用词不同 |
| 同样五个公开对应词、同样 10 段留出录像，在五个词中选 | 仅公开样本训练为 10/10，加自采后也是 10/10 |

这 40 段来自同一采集包，早前用于诊断旧 How2Sign 翻译模型。开发时换录制者较容易将 **I understand / I don't understand** 判成 **See you tomorrow**，也有 **I'm hungry / I feel tired** 判成 **Thank you**。隔天重录和新签者还需单独测量。

同一份已锁定的头已安装到本机工作台。从 40 个留出原始 MP4 重新调用真实网页 API，全部使用上传名 `camera.mp4`。后端重新解码、提点，保留 4,273/4,273 帧并给出 **40/40** 正确文字。M4 CPU 热服务下，从 HTTP 提交到客户端轮询获得文字，中位 10.93 秒、P95 14.87 秒、最慢 22.53 秒，38/40 在 15 秒内完成。该时段另有两次交互验收共用队列。浏览器单独导入一段否定表达，保留 124 帧，点击到结果 14.20 秒，正确输出 `I don't understand` 并可加入对话。句子模式公开对照保留 42 帧，实际输出 `Thank you very much.`。

在原 v2.1 词级界面另选一段留出的问候录像，手动将起点设为 0.10 秒，确认 2.57 秒选区后提交。模型保留选区的 77/77 帧，返回 `Hello`，点击到可见文字共 8.10 秒。这次交互单独计时。

## 在新录像上验收

模型固定后，原两位成员分别隔天录 20 项各一次，再请新成员录每项两次，分开报告这两种场景。加入一些词表外手势，记录被错认的次数。单段可直接走网页。批量验收可在本机已启动的同一个服务上运行：

```sh
python -m recognition.evaluate_videos --video-root "/path/to/new-videos" --manifest "/path/to/new-index.csv" --output "/path/to/private/new-results.jsonl"
```

CSV 表头为 `relative_path,intended_label,duration_seconds`，填写视频轨时长与预期英文。脚本使用网页的自动选择，统一以 `camera.mp4` 上传，只在响应后按原文逐字核对并保留英文、帧数和耗时。句子还可人工核对同义表达。诊断时可指定 `--mode vocabulary` 复现原词级评估，此时词表外样本的目标英文留空。首次采集的新录像应先验收，再决定哪些录像可以加入下一版训练。

### 本地合并版本

本地工作台同步自团队分支 `fde57f7db7099393d5cefbd1ca331b0cf280f344`，同时保留 Seedance 路由和视频裁剪预览。运行时优先使用仓外词汇目录的已安装分类头。在尚未安装分类头时，工作台可以直接加载 `artifacts/vocabulary/` 中逐一通过 SHA256 核对的发布文件。已有 Stage-A 运行环境的项目副本可直接执行 `npm run studio`。代码仓库和外部运行目录的使用约定照常适用。
