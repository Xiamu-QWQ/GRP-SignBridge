# How2Sign日常表达测试片段

用户随后要求改用包含完整语句的长上下文，请优先运行 [完整原片与多句段落测试包](../how2sign-context/README.md)。本目录保留旧16段和对应证据，便于对照切片问题，不覆盖或删除旧运行。

2026-11-07按用户选定的30条日常表达检索并下载。本目录含16个真实How2Sign公开视频和完整原始英文，用于本地推理检查；这些片段均来自官方train，不作为独立准确率测试集。

已检索官网三份重对齐英文标注共35,263行：train 31,165、val 1,741、test 2,357。镜像标注与官网下载文件逐字节一致。忽略大小写、标点和多余空白后，30条候选中只有 `Hello.`、`How are you?`、`Are you ready?` 三条存在完整原句；本包选取其中6个视频，另有10个明确标记的相关／上下文片段。其余条目未用无关视频替代。

## 直接运行

在代码仓库根目录运行前三段问候，先验证入口：

```sh
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a infer --sample-manifest data/public/how2sign-daily/manifest.json --device cpu --limit 3
```

运行全部16段：

```sh
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a infer --sample-manifest data/public/how2sign-daily/manifest.json --device cpu
```

只校验模型与公开样本：

```sh
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a verify --sample-manifest data/public/how2sign-daily/manifest.json
```

正常进程可用 `--device auto` 或 `--device mps` 尝试Apple GPU；CPU是本机已验证的入口。完整环境见 [阶段A复现说明](../../../docs/stage-a-reproduction.md)。

终端逐条显示 `reference`、`prediction` 和耗时，末尾给出 `Run report:`。JSON报告、点位与诊断图保存在仓外 `../runtime/unisign-stage-a/runs/<UTC时间>-<设备>-<精度>/`。参考英文只进入报告，模型生成不读取参考答案；不会自动训练或修改权重。

本机已用替换后的前三段完成CPU入口检查，输出依次为 `Hi!`、`Hi!`、`Hi.`。完整历史及旧切片错误保留在 [EXP-002](../../../docs/experiments/EXP-002-how2sign-daily.md)；不表示其余全部片段已翻译正确。

## 匹配与边界

- `exact_text`：完整原句在词面上一致，只忽略标点／大小写。
- `greeting_variant`：如Hi与Hello的问候变体，字面标签保持原样。
- `contains_target`：原句包含目标短语及额外内容，测试整段，保留完整英文。
- `related_not_equivalent`：仅相关，例如Thank you不包含for your help，See you soon不是See you tomorrow。

[coverage.json](coverage.json)逐项列出30条查询、原句命中数、已下载视频及差异；[manifest.json](manifest.json)记录视频SHA256、原始train归属、原文、源视频ID、标注版本和来源。

优先取得的9段来自明确按官方重对齐时间重新切出的公开镜像，已按提供方SHA256验证。其余7段来自公开的旧句子切片ZIP，可能与重对齐边界不同；表格分别标记。抽查旧片时发现过只有休息姿势的问候片段，因此替换可取得的重对齐版本并保留仓外原片与首轮试跑记录。所有片段都已完整解码检查，尚未由熟练ASL使用者逐条认证动作／句界，不能作为手语教学示范或直接标为合格自采训练数据。

非常短的片段以及原始切片中的边界问题可能引起漏译或误生成。测试时先看视频与点位，再比较完整原始英文；不能把相关长句强制当成目标短句，也不能把本包结果视为30条日常句式均已支持。

## 来源与使用

官方数据：[How2Sign](https://how2sign.github.io/)，Duarte等，CVPR 2021，CC BY-NC 4.0。镜像：[martinctl/how2sign-asl-clips](https://huggingface.co/datasets/martinctl/how2sign-asl-clips)，revision `cfe9b6482aa34d6f6bda1974a7b7cae822c16613`；[VieSignLang/how2sign-clips](https://huggingface.co/datasets/VieSignLang/how2sign-clips)，revision `1231830fc1e8d77555a245ca22353b144e168111`。

ZIP只通过HTTP范围读取目录和选中成员，核对成员CRC32并锁定提取文件SHA256；清单中的整包SHA256来自提供方，未声称已下载并校验整包。直接视频核对了提供方LFS SHA256和字节数。每个视频的具体来源和切分方式均在清单中。

本目录仅为用户授权的公开研究素材例外，二进制使用Git LFS。自采参与者素材继续按 [数据治理](../../../docs/data-governance.md) 保存，未扩展该例外。

## 视频与原始语句

| ID | 视频与原始英文 | 对应候选 | 匹配 | 实际时长 | 视频切分 |
| --- | --- | --- | --- | ---: | --- |
| D001 | [Hello.](samples/-0N0jbyBW6g_0-5-rgb_front.mp4) | S001 | 完整原句 | 0.500秒 | 重对齐镜像 |
| D002 | [Hello!](samples/-0daC3SWCPQ_0-5-rgb_front.mp4) | S001 | 完整原句 | 0.417秒 | 重对齐镜像 |
| D003 | [Hi.](samples/--8pSDeC-fg_0-5-rgb_front.mp4) | S001 | 问候变体 | 0.500秒 | 重对齐镜像 |
| D004 | [How are you?](samples/1xKU91ggLeI_2-5-rgb_front.mp4) | S003 | 完整原句 | 0.417秒 | 原始切片，需复核 |
| D005 | [How are you?](samples/3bw1RCf2ZrY_0-3-rgb_front.mp4) | S003 | 完整原句 | 0.417秒 | 原始切片，需复核 |
| D006 | [How are you?](samples/fCF65sNmII8_2-3-rgb_front.mp4) | S003 | 完整原句 | 0.458秒 | 原始切片，需复核 |
| D007 | [Are you ready?](samples/cQBrXCcfDyc_22-5-rgb_front.mp4) | S026 | 完整原句 | 0.667秒 | 原始切片，需复核 |
| D008 | [Teri: Are you ready?](samples/0psMj0gsJjs_8-5-rgb_front.mp4) | S026 | 包含目标及额外内容 | 1.208秒 | 重对齐镜像 |
| D009 | [Thank you.](samples/-0N0jbyBW6g_11-5-rgb_front.mp4) | S006 | 仅相关，非等义 | 0.833秒 | 重对齐镜像 |
| D010 | [Thank you.](samples/-8tIt1vEinQ_25-8-rgb_front.mp4) | S006 | 仅相关，非等义 | 0.458秒 | 重对齐镜像 |
| D011 | [Teri: Sorry.](samples/0psMj0gsJjs_34-5-rgb_front.mp4) | S007 | 仅相关，非等义 | 1.875秒 | 重对齐镜像 |
| D012 | [All you have to say is, excuse me just a minute, and if you're funny you can make a joke.](samples/-BKq3iOBB9k_19-3-rgb_front.mp4) | S008 | 包含目标及额外内容 | 6.875秒 | 重对齐镜像 |
| D013 | [See you soon.](samples/1El9Lb_fT68_21-5-rgb_front.mp4) | S009 | 仅相关，非等义 | 0.667秒 | 原始切片，需复核 |
| D014 | [Thank you and have a good day.](samples/atQrRCf_Xxw_15-8-rgb_front.mp4) | S010 | 包含目标及额外内容 | 1.542秒 | 原始切片，需复核 |
| D015 | [I understand that, I just don't do it.](samples/0ybfW9vFAZ4_12-5-rgb_front.mp4) | S014 | 包含目标及额外内容 | 2.583秒 | 原始切片，需复核 |
| D016 | [I'm ready to go.](samples/-BKq3iOBB9k_8-3-rgb_front.mp4) | S027 | 仅相关，非等义 | 1.292秒 | 重对齐镜像 |
