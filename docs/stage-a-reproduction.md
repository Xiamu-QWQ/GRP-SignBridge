# 阶段A 美国手语单片段推理复现

新组员要运行当前完整网页、后端与模型，请先使用 [新电脑安装指南](team-quickstart.md) 中的 `npm run setup`。本页保留阶段A原始本机复现记录及CLI用法；历史本机绝对路径不是安装前提。

2026-11-04 已在本机完成冻结模型的文件推理：How2Sign ASL视频 → RTMW关键点 → Uni-Sign Pose → 英文句子。三个预选公开训练样本均执行完成，译文存在差异，详见 [实际实验记录](experiments/EXP-001-asl-stage-a.md)。这不是连续视频服务，也不是80词覆盖或独立准确率验收。

## 本机已经准备好的内容

- MacBook Air，Apple M4，16GB内存；Python 3.12独立虚拟环境。
- PyTorch 2.6.0、Transformers 4.40.2、ONNX Runtime 1.20.1，实际依赖见 [macOS环境锁定文件](../recognition/requirements-stage-a-macos.lock.txt)。
- 官方 Uni-Sign commit `eed438bcb49e30405cd6ccdfcccca330c134e830`，外部源码保持未修改。
- How2Sign pose-only任务权重、mT5配置／tokenizer、YOLOX tiny与RTMW模型，以及三个英文标签匹配的公开训练片段。
- 2026-11-05 按用户要求，公开模型、tokenizer和三个样本视频迁入仓内 `artifacts/stage-a/`，默认无需传路径。二进制由Git LFS管理，环境／源码／缓存和原始运行记录仍在仓外。
- 独立环境、官方源码checkout、动态缓存、点位、预览和原始结果仍在 `../runtime/unisign-stage-a/`，本机绝对位置为 `/Users/xiamu/Desktop/year3/GRP/runtime/unisign-stage-a`。代码主流程见 [图解](code-flow.md)。

## 直接复现本机样本

在项目目录执行：

```sh
cd /Users/xiamu/Desktop/year3/GRP/signbridge
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a verify
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a infer --device mps --clip=--8pSDeC-fg_1-5-rgb_front.mp4
```

该片段实际参考与输出均为 `My name is Dr. Art Bowler.`。样本编号以 `--` 开头，因此用 `--clip=样本编号` 的等号形式。

运行三个锁定样本：

```sh
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a infer --device mps
```

CPU也已实测可以复现上面这一小段：

```sh
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a infer --device cpu --clip=--8pSDeC-fg_1-5-rgb_front.mp4
```

处理本地其他单片段视频：

```sh
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a infer --device auto --video /absolute/path/asl-clip.mp4
```

运行用户要求的 [How2Sign日常表达测试包](../data/public/how2sign-daily/README.md)：

```sh
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a infer --sample-manifest data/public/how2sign-daily/manifest.json --device cpu
```

增加 `--limit 3` 只运行前三段。该显式清单入口保留原始英文和数据划分，报告保存清单SHA256；近似表达不改成候选答案。默认三个Stage-A样本及普通 `--video` 入口继续保留。清单还可传给 `verify` 校验全部公开文件。

用户要求改测完整段落后，优先运行 [上下文包](../data/public/how2sign-context/README.md)：

```sh
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a infer --sample-manifest data/public/how2sign-context/manifest.json --device cpu --max-frames 1024 --max-new-tokens 256
```

增加 `--limit 2` 先测How are you和I understand的完整上下文。此包要求全部帧进入模型，1024预算覆盖当前最多502帧；预算不足将报错。较长输入的模型／时延表现见 [EXP-004](experiments/EXP-004-how2sign-context.md)，不能视为单纯加长就一定更准。

本地输入没有自动推断的数据集身份或参考译文，报告将其标为未核验本地输入。模型始终固定在 How2Sign ASL任务；视频中是否为正确 ASL仍需人工核验。阶段A默认单片段最长30秒；连续缓冲、分段和对话接口在后续实施。

每次运行生成新的 `runs/<UTC时间>-<设备>-<精度>/result.json`，保存输入SHA256、模型／源码／配置标识、实际译文、参考文本（如有）和分项耗时。点位和诊断预览保存在同一外部目录。错误也保留，不覆盖之前运行。

## 另一台电脑首次准备

使用独立 Python 3.12环境；下面假设本机已经有 `python3.12`。不要安装到现有 Web开发环境。

```sh
python3.12 -m venv ../runtime/unisign-stage-a/.venv
../runtime/unisign-stage-a/.venv/bin/python -m pip install -r recognition/requirements-stage-a.txt
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a prepare
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a verify
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a infer --device auto
```

`prepare` 需要联网、Git与curl，固定源码版本并按 [资产锁定清单](../recognition/configs/stage-a-assets.json) 下载、校验文件；保留至少6GiB磁盘余量。资源目录可用 `--asset-root /path/to/public-assets` 调整；`--runtime-root /approved/external/path` 只调整环境／源码／缓存／输出目录，仍须位于仓外。ONNX已就绪时不要求再次下载原ZIP归档。

获得包含资产的提交后，新电脑先安装Git LFS并执行 `git lfs install`、`git lfs pull`。推理需要实际二进制，不能使用Git索引里的指针文本。本机使用经官方release SHA256校验的Git LFS 3.8.1，工具位于仓外 `../runtime/unisign-stage-a/tools/git-lfs/git-lfs-3.8.1/`，仅配置当前仓库的过滤器、别名及钩子，未改全局设置。

本机实际使用 Codex捆绑的Python 3.12创建环境，未修改已有系统／Conda Python。macOS精确依赖锁记录的是本机安装结果；Linux/CUDA环境还需实际验证，不宣称已复现。模型的MPS执行在本机正常进程可用，受限沙箱可能看不到GPU，此时可显式选择CPU。

## 对上游的适配及边界

1. 固定任务 `How2Sign` 和英文输出，拒绝其它手语配置与错误任务权重。
2. 直接加载仓外官方模型结构，运行时只取 `datasets.py` 内两个原始预处理函数，避免导入不需要的CUDA／DeepSpeed训练工具；原始源码不改写或复制入本仓库。
3. 已核实完整ASL任务checkpoint包含全部mT5参数，使用配置构造空模型后严格恢复627个state项，缺失／意外键均为0。因此不重复下载2.33GB通用mT5权重；配置和tokenizer独立固定。
4. 显式选择CPU／MPS／CUDA及数值精度，关闭上游默认CUDA autocast。本次实测float32，与上游示例的bfloat16设置不同，不冒充论文指标复现。
5. 姿态采用上游lightweight配置，ONNX Runtime CPU；每帧保存时间戳，保留双手、身体和面部。当前不做跳帧加速。
6. 默认沿用有序随机采样并固定seed 42，最多256帧；可用 `--sampling uniform` 做后续确定性时序覆盖对照。当前三个短样本都小于256帧，未触发长序列采样。
7. 推理使用本地文件并关闭Hugging Face在线读取，视频和点位不发送到模型API。全部缺失身体／手部观察时不启动生成；这不是已验证的开放集拒识方案。

## 数据与来源

原始英文标签取自固定Uni-Sign源码的 `data/How2Sign/labels.train`。三个视频通过 `martinctl/how2sign-asl-clips` 的公开镜像取得，镜像revision、提供方LFS校验值、视频SHA256和原始How2Sign片段名均写入资产清单。下载前按参考文本长度与不同源视频优先选择，未根据模型输出挑样本。

这些是训练样本，只用于输入输出和环境验证；不能据此计算独立测试准确率。视频镜像的实际帧率约24fps，原始解码信息已记录，不将其替换成规划采集参数30fps。

原始来源：[Uni-Sign](https://github.com/ZechengLi19/Uni-Sign)、[ASL任务权重](https://huggingface.co/ZechengLi19/Uni-Sign)、[How2Sign](https://how2sign.github.io/)、[样本镜像](https://huggingface.co/datasets/martinctl/how2sign-asl-clips)。模型／How2Sign非商业研究条款、第三方代码与点位模型条款分别核实；未给整个运行目录另行授予开源许可。

## 检查命令

```sh
../runtime/unisign-stage-a/.venv/bin/python -m pip check
../runtime/unisign-stage-a/.venv/bin/python -m unittest discover -s tests/recognition -v
```

当前已通过9项输入、语言／时序和资源边界检查、资产完整性检查、CPU和MPS样本推理。2026-11-05迁移后CPU再次输出 `My name is Dr. Art Bowler.`，片段处理6.701秒，不含模型启动。原始报告为外部运行目录 `runs/20261105T022525Z-cpu-float32/result.json`。另有19项仓库保护测试及7个LFS指针校验通过；在临时索引中检查交付内容，真实暂存区未改动。完整历史运行记录见 [EXP-001](experiments/EXP-001-asl-stage-a.md)。第二位成员尚未独立复现。
