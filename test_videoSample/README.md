# 日常ASL视频测试样本

本目录位于仓库最外层 `test_videoSample/`。共有14段公开How2Sign ASL视频，可直接导入Web；文件名就是对应的原始英文句义，中文辅助含义列在下表。

**在仓库根目录运行 `npm run studio` → Import a video → 从本目录选择MP4 → Translate video。**

## 完整性与标签口径

- 完整保留发布方提供的每个句子视频文件，下载后只改文件名；没有再次剪辑、拼接、补帧、变速或转码。
- 这些是发布方按官方重对齐时间提供的句子文件，**不是整场长视频**。原始长录制可见旧的 [上下文包](../data/public/how2sign-context/README.md)。
- 所有视频已完整解码并核对镜像提供方SHA256。句子边界和ASL含义没有经本项目熟练签者逐一认证；原始数据本身可能存在对齐差异。
- 英文标签保持原文，文件名仅去掉Windows不支持的问号等标点；不会把较长句子改名成单个Hello。中文是辅助释义，不代替英文评测参考。
- 全部来自How2Sign train，只用于手动功能测试；不能据此计算独立准确率，也没有按模型输出挑选样本。新目录不包含旧的0.5秒问候切片。

## 样本索引

| 视频文件／原英文含义 | 中文辅助含义 | 时长 | 场景 |
| --- | --- | ---: | --- |
| [Hi, this is Sean Hobson.](<Hi, this is Sean Hobson.mp4>) | 你好，我是Sean Hobson。 | 2.25s | greeting |
| [Hi, I'm Jeanette Welker.](<Hi, I'm Jeanette Welker.mp4>) | 你好，我是Jeanette Welker。 | 3.67s | introduction |
| [My name is Dr. Art Bowler.](<My name is Dr. Art Bowler.mp4>) | 我的名字是Art Bowler博士。 | 2.58s | introduction |
| [Thank you very much.](<Thank you very much.mp4>) | 非常感谢。 | 1.75s | thanks |
| [Thank you for listening.](<Thank you for listening.mp4>) | 感谢聆听。 | 1.88s | thanks |
| [Stay safe, and we'll see you next time.](<Stay safe, and we'll see you next time.mp4>) | 注意安全，我们下次再见。 | 2.17s | goodbye |
| [You ready to give it a try?](<You ready to give it a try.mp4>) | 你准备好试一下了吗？ | 2.96s | readiness |
| [Let's do that one more time.](<Let's do that one more time.mp4>) | 让我们再做一遍。 | 1.88s | repeat |
| [Let's go over there.](<Let's go over there.mp4>) | 让我们去那边。 | 4.21s | location |
| [How do you feel about yourself?](<How do you feel about yourself.mp4>) | 你对自己的感觉如何？ | 2.08s | question |
| [What kind of jobs have you had before?](<What kind of jobs have you had before.mp4>) | 你以前做过哪些工作？ | 3.08s | question |
| [Can you show us some sit-ups, please?](<Can you show us some sit-ups, please.mp4>) | 请给我们示范几个仰卧起坐，可以吗？ | 2.29s | request |
| [I am not doing that again.](<I am not doing that again.mp4>) | 我不会再做那件事了。 | 2.13s | negation |
| [The water should be warm not cold, not hot.](<The water should be warm not cold, not hot.mp4>) | 水应该是温的，不冷也不热。 | 4.96s | daily_instruction |

## 来源与使用

原始数据：[How2Sign](https://how2sign.github.io/)，Duarte et al., *How2Sign: A Large-scale Multimodal Dataset for Continuous American Sign Language*, CVPR2021。How2Sign以 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) 提供非商业研究使用，原作者署名及条件继续适用。

视频来自 [martinctl/how2sign-asl-clips镜像](https://huggingface.co/datasets/martinctl/how2sign-asl-clips)，固定revision `cfe9b6482aa34d6f6bda1974a7b7cae822c16613`。原始片段ID、英文、源时间、逐文件URL、提供方SHA256及重命名记录在 [manifest.json](manifest.json)。视频内容与镜像字节相同，未另授许可。

二进制通过Git LFS保存。刚克隆后若看到的是很小的文本指针，先运行 `git lfs pull`。本目录仅限这份清单里的公开样本，不接收组员或用户现场录制；私人影像仍留在获准的仓外位置。
