# How2Sign完整原片与多句上下文测试

2026-11-07按用户要求，改用包含目标语句的完整句子段落。这里保存7段完整ASL原始录制，以及从中直接提取的8段连续上下文视频，时长约7–21秒。完整原片约1.27GB，段落约33.65MB；均为How2Sign train研究数据，二进制使用Git LFS。

原片来自公开源ZIP的完整MP4成员，核对大小和CRC32后锁定SHA256。新增段落由本次从单个完整原片的真实时间轴提取，保留画幅、帧率和动作顺序，编码为H.264；没有拼接之前的一秒切片、复制帧或放慢动作。目标语句周围的其他句子也纳入完整英文参考，不再把整个视频的答案写成一个Hello。

## 运行完整段落

在代码仓库根目录执行全部8段：

```sh
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a infer --sample-manifest data/public/how2sign-context/manifest.json --device cpu --max-frames 1024 --max-new-tokens 256
```

先运行两个重点失败案例的完整上下文，即How are you和I understand：

```sh
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a infer --sample-manifest data/public/how2sign-context/manifest.json --device cpu --max-frames 1024 --max-new-tokens 256 --limit 2
```

终端逐段显示整段 `reference`、`prediction` 与处理耗时，最后输出 `Run report:`。原始报告和点位保存在仓外 `../runtime/unisign-stage-a/runs/<UTC时间>-<设备>-<精度>/`，不会覆盖旧16段的运行。

这批视频最多502帧，命令中的1024预算能保留全部帧；清单要求全帧输入，忘记增加预算时会报错，拒绝悄悄抽稀。256个生成token只是放宽输出上限，不能强制模型译出全部语义；如果提前结束、漏掉句子或替换词义，仍按实际结果记录。旧版默认256帧的短片复现入口继续保留。

本机已按上述命令预检C002、C008，两段全部帧均送入。输出已接近对应段落主题，但仍漏问候、误写角色，以及把否定／人称改错；完整参考、原始输出和耗时见 [EXP-004](../../../docs/experiments/EXP-004-how2sign-context.md)。其余6段未声称已全部推理正确。

用户随后已完整运行8段。逐条完整英文／输出、与旧短片比较及3个已知句界单句对照见 [EXP-005](../../../docs/experiments/EXP-005-context-full-review.md)。按英文参考，8段均仍有至少一个重要问题；完整单句分段能恢复部分遗漏，但否定／人称错误尚未解决。不能将本包结果当成未来自采简单句的准确率保证。

## 测试范围

当前Uni-Sign How2Sign权重主要按句子片段训练。本包用于检验“短片截断”和“模型在完整上下文上的能力”，不保证段落越长越准确，也没有把模型重新训练为段落翻译器。本轮是离线质量诊断，连续输入及约15秒输出目标另外验收。

英文逐句取自官网重对齐标注，并按原片顺序组成段落，句子时间范围和源文件哈希均保存在 [manifest.json](manifest.json)。官方字幕不是逐条ASL语言认证，特别是此前D010等异常，仍需观察完整原片的动作是否与文字对应。完整源字幕见 [source-transcripts.json](source-transcripts.json)。

旧的16个短片、原始英文和用户输出保持不变，见 [旧测试包](../how2sign-daily/README.md)；逐条错误分析见 [EXP-003](../../../docs/experiments/EXP-003-how2sign-daily-error-analysis.md)。本包没有补出How2Sign中原本缺失的全部30条日常表达，也不把instructional视频中的上下文改写成自采对话。

## 段落与完整英文

实际运行顺序优先C002、C008，再运行其他段落。对应旧片ID便于观察加入上下文前后的变化，不能仅以英文长度或字符匹配算独立准确率。

| ID | 视频与场景 | 时长 | 帧数 | 原始参考句数 | 对照旧片 |
| --- | --- | ---: | ---: | ---: | --- |
| C002 | [How are you与自我介绍](samples/paragraphs/C002.mp4) | 14.958秒 | 359 | 3 | D005 |
| C008 | [I understand与后续完整表达](samples/paragraphs/C008.mp4) | 8.542秒 | 205 | 2 | D015 |
| C001 | [Hello与自我介绍](samples/paragraphs/C001.mp4) | 16.600秒 | 398 | 4 | D002 |
| C003 | [Are you ready与完整问答上下文](samples/paragraphs/C003.mp4) | 20.917秒 | 502 | 6 | D007 |
| C004 | [I'm ready to go的前后表达](samples/paragraphs/C004.mp4) | 12.000秒 | 288 | 3 | D016 |
| C005 | [Excuse me与joke完整上下文](samples/paragraphs/C005.mp4) | 13.042秒 | 313 | 3 | D012 |
| C006 | [完整结尾与Thank you字幕核对](samples/paragraphs/C006.mp4) | 7.000秒 | 168 | 3 | D010 |
| C007 | [完整致谢与Have a good day](samples/paragraphs/C007.mp4) | 8.833秒 | 212 | 2 | D014 |

### C002 How are you与自我介绍

How are you? Jeff Klein here vodka connoisseur and resident bartender here at Beak's Old Florida in St. Petersburg. And I'm going to tell you about the best Smirnoff vodka.

### C008 I understand与后续完整表达

I understand that, I just don't do it. I paint the way I feel intuitively that I should go.

### C001 Hello与自我介绍

Hello! We are Terry and Laura Neven. I am the administrator of California educators and principal of Sunland Christian School. This clip we will talk about the benefits to home schooling.

### C003 Are you ready与完整问答上下文

We'll tap once here, and tap once here. When I count to three, let go. Are you ready? One, two, three, and the dollar is gone! Where could it be, you might ask. Well, we have an orange right here.

### C004 I'm ready to go的前后表达

That's one. You might drop them, and then what happens, you're already nervous, you're scrambling, you're scrambling, okay, okay, okay, I got it. I'm ready to go.

### C005 Excuse me与joke完整上下文

Visualize success, remember. All you have to say is, excuse me just a minute, and if you're funny you can make a joke. Remember, only if you're funny.

### C006 完整结尾与Thank you字幕核对

So don't be afraid to put colors together. Pink and brown, do something cool with the brown letters with a pink background and it'll look nice. Thank you.

### C007 完整致谢与Have a good day

So these local farmers usually don't put their produce until it's nice and ripe, so look out for that guys. Thank you and have a good day.


## 完整原始录制

以下原片保留供回看动作、核对前后文。推理清单默认只运行上面的8个段落，不将数分钟原片直接当作一个句子送入模型。

| 完整原片 | 实际时长 | 大小 |
| --- | ---: | ---: |
| [-0daC3SWCPQ](samples/full_sources/-0daC3SWCPQ-5-rgb_front.mp4) | 110.90秒 | 138.3MB |
| [3bw1RCf2ZrY](samples/full_sources/3bw1RCf2ZrY-3-rgb_front.mp4) | 75.17秒 | 93.8MB |
| [cQBrXCcfDyc](samples/full_sources/cQBrXCcfDyc-5-rgb_front.mp4) | 238.17秒 | 297.5MB |
| [-BKq3iOBB9k](samples/full_sources/-BKq3iOBB9k-3-rgb_front.mp4) | 119.29秒 | 149.1MB |
| [-8tIt1vEinQ](samples/full_sources/-8tIt1vEinQ-8-rgb_front.mp4) | 114.04秒 | 142.4MB |
| [atQrRCf_Xxw](samples/full_sources/atQrRCf_Xxw-8-rgb_front.mp4) | 111.83秒 | 139.6MB |
| [0ybfW9vFAZ4](samples/full_sources/0ybfW9vFAZ4-5-rgb_front.mp4) | 246.96秒 | 308.0MB |

## 来源和处理记录

官方数据：[How2Sign](https://how2sign.github.io/)，Duarte等，CVPR 2021，CC BY-NC 4.0。原始录制镜像为 `VieSignLang/how2sign-clips`，固定revision `1231830fc1e8d77555a245ca22353b144e168111`。只通过HTTP范围读取需要的分卷成员，没有下载整套数百GB文件；整卷校验值来自提供方，完整成员的解压尺寸／CRC32和本地SHA256已核对。

段落提取工具为经官方PyPI包SHA256校验的 `imageio-ffmpeg 0.8.1`，捆绑FFmpeg 9.0，安装在仓外独立工具目录，没有改变模型依赖。每段的源时间、源文件哈希、完整英文及FFmpeg命令均在清单中。原始模型权重、旧视频、旧参考和旧输出没有改写；数据准备和测试阶段没有进行训练。
