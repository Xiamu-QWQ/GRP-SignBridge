# EXP-005 完整段落逐条复核与优化顺序

日期：2026-11-07。复核用户完整运行的8段上下文，补做3个已知句界的缓存关键点对照。输入完整后，部分样本由无关回答变成了主题相关的输出，但按当前英文参考，每段仍至少有一处重要漏译或语义替换。不能据此报告完整段落已准确，也不能从这8段推出自采简单语句将提升多少。

第一版限定为简单日常ASL短句是合理的任务范围。可期待更少的生僻词、指拼姓名和跨句关系，但签者、镜头、背景和动作熟练度也会改变；收益须通过合格自采数据、实际适配和按人留出评估验证。仅增加句子目录不会更新当前冻结模型。

## 运行和检查依据

- 用户完整运行：`runs/20261107T073447Z-cpu-float32/result.json`，北京时间15:34:47–15:39:07，8段全部执行完成。
- 模型：固定How2Sign pose-only checkpoint，CPU float32，627项state严格恢复，beam=4；本轮没有训练、修改权重或覆盖原始结果。
- 输入：清单SHA256与运行记录一致，8段视频实际SHA256匹配；168–502帧全部保留，未随机抽帧或只取开头。
- 解码：`max_new_tokens=256`，实际输出24–58个token（含特殊符号），8段都以EOS结束。遗漏不是因为触及256上限；继续加大输出上限不能强制恢复句义。
- 观察范围：基于原始英文的语义复核与时序证据，尚未由熟练ASL使用者逐条认证全部视频／参考。原片与官方标注本身的误差仍需核验。
- 机器记录：[完整审查JSON](EXP-005-context-full-review.json)，保存源报告指纹、逐条原文／输出／错误类型、旧片对照和单句实验。

所有素材均为公开train。旧16段与新8段的语义范围、时间窗、输出参考、帧预算和生成上限均不同，不能把两组直接相减成“准确率提升百分比”。[How2Sign官方](https://how2sign.github.io/)也提示原始句子切片可能未对齐ASL动作。

## 八段的关键对比

| ID | 保留的原意 | 主要遗漏或替换 | 与旧短片比较 |
| --- | --- | --- | --- |
| C001 | 问候、姓名和学校职务大部 | We are变成I'm，漏掉最后介绍home schooling主题的句子 | 旧问候本来已对；增加上下文后未完整覆盖新增内容 |
| C002 | Jeff Klein、伏特加介绍主题 | 漏How are you及地点，resident bartender改成owner | 由Good变得更相关，但目标问句仍未译出 |
| C003 | 局部here、count、where词汇 | 敲击／数三下／放手／美元消失关系紊乱，漏准备问句，orange变survey | 原目标仍漏，未见可靠改善 |
| C004 | I'm ready to go | 丢掉卡片和紧张信息，新增my mouse／spinning，重复okay更多 | 目标短句维持正确，长上下文新增错误 |
| C005 | make jokes、funny等局部内容 | 漏Visualize success、excuse me，新增dream／documentary／kid | 旧片至少保留excuse me；长段未改善 |
| C006 | pink／brown及配色主题 | pink background改成blue，新增house／circle，漏Thank you | 主题更贴近，但原致谢目标仍没有恢复 |
| C007 | 没有足够核心句义可确认 | farmers／produce／ripe丢失，出现shooter和反复going，致谢祝福皆漏 | 旧片至少有Have a nice day；本次更差 |
| C008 | I understand与第二句绘画直觉内容大部 | I just don't do it变成you do it，否定与人称错 | 由数数变得明显更相关，关键含义仍不正确 |

## 完整英文和模型输出

以下逐字保留用户本次运行的参考与预测，不用候选日常句替换原文。

### C002

原始英文：

> How are you? Jeff Klein here vodka connoisseur and resident bartender here at Beak's Old Florida in St. Petersburg. And I'm going to tell you about the best Smirnoff vodka.

模型输出：

> My name is Jeff Klein vodka connoisseur and owner of Beak's Old Florida Smirnoff vodka and I would like to talk to you about the best Smirnoff vodka.

Jeff Klein和伏特加介绍主题得到恢复。 遗漏How are you和St. Petersburg；resident bartender被改为owner，角色改变。

### C008

原始英文：

> I understand that, I just don't do it. I paint the way I feel intuitively that I should go.

模型输出：

> I understand that you do it, and I paint the way I feel intuitively that I should go.

保留I understand和第二句intuitively painting的大部分内容。 I just don't do it变为you do it，否定丢失、人称改变。

### C001

原始英文：

> Hello! We are Terry and Laura Neven. I am the administrator of California educators and principal of Sunland Christian School. This clip we will talk about the benefits to home schooling.

模型输出：

> Hi I'm Terry and Laura Neven I'm the administrator of California educators and principal of Sunland Christian School.

问候、姓名及学校职务大部保留。 We are变成I'm；末句介绍home schooling主题完全遗漏。

### C003

原始英文：

> We'll tap once here, and tap once here. When I count to three, let go. Are you ready? One, two, three, and the dollar is gone! Where could it be, you might ask. Well, we have an orange right here.

模型输出：

> Once again, and once it's only there, when it counts to two, three, and one goes out where it could be asked, well, we have a survey here.

保留部分here、count、where等表面词汇。 敲击、数到三后放手和美元消失等关系紊乱；Are you ready漏译；orange变成survey。

### C004

原始英文：

> That's one. You might drop them, and then what happens, you're already nervous, you're scrambling, you're scrambling, okay, okay, okay, I got it. I'm ready to go.

模型输出：

> I think that that's probably going to happen, and as you're spinning around, ok, okay, okay, okay, okay, okay, I've got my mouse, and I'm ready to go.

末尾I'm ready to go仍正确，保留部分okay重复。 丢失掉卡片和紧张语义；新增spinning around和my mouse；重复okay比参考更多。

### C005

原始英文：

> Visualize success, remember. All you have to say is, excuse me just a minute, and if you're funny you can make a joke. Remember, only if you're funny.

模型输出：

> But, what you're going to dream of when you're going to be making a documentary is if you're a kid and you can make jokes, remember only if it's a funny

仅保留make jokes及结尾funny等局部信息。 Visualize success及excuse me未保留；新增dream、documentary和kid，主要句义改变。

### C006

原始英文：

> So don't be afraid to put colors together. Pink and brown, do something cool with the brown letters with a pink background and it'll look nice. Thank you.

模型输出：

> You want to make your house a little bright so that the pink and the brown are really good, maybe a brown letters, a blue background is going to be a really good circle with color.

恢复pink、brown和颜色组合的主题。 pink background变为blue background；新增house/circle，末尾Thank you遗漏。

### C007

原始英文：

> So these local farmers usually don't put their produce until it's nice and ripe, so look out for that guys. Thank you and have a good day.

模型输出：

> Because these guys are going to be the shooter, they're going to wait until they're ready to go, they're going to be gone, they're going

没有足够的核心句义可按参考确认。 local farmers/produce/ripe的意义丢失，出现shooter和反复going；Thank you及have a good day都没有保留。


## 完整单句对照

为判断多句输入是否引入额外困难，从同一次运行的缓存关键点中按官方已有句界提取三个完整单句，前后各留约0.3秒上下文，并复用相同模型、CPU float32、beam=4及256生成上限。没有重新跑RTMW、没有训练或更换图像编码。每个片段重新使用原始每片段归一化；因此该对照衡量“按现有管线分句”整体条件，不单独证明长度这一项的因果。

先用C008的全部缓存关键点重放，输出与用户完整段落逐字相同，确认缓存路径可复现。新记录位于该运行仓外 `analysis/sentence-ablation.json`。这是使用已知人工时间标注的对照，不表示自动分段已实现；句界仍待ASL复核，不能把3个案例当作独立准确率。

| 对照 | 原始参考 | 单句输出 | 观察 |
| --- | --- | --- | --- |
| C001末句，约6.0秒、144帧 | This clip we will talk about the benefits to home schooling. | In this clip we're going to talk about benefits to home schooling. | 段落中完全漏掉的主题句，单独输入后基本恢复 |
| C008否定句，约3.8秒、92帧 | I understand that, I just don't do it. | I understand who you do it. | 单句仍丢否定且人称／关系错误，不能把该问题全归因跨句 |
| C005核心句，约7.5秒、179帧 | All you have to say is, excuse me just a minute, and if you're funny you can make a joke. | What would you tell me to do is, excuse me a minute, and if you're funny you can make a joke. | excuse me／funny／joke核心信息恢复更多，开头关系仍有偏差 |

这支持优先测试“完整单句翻译后按时间拼接”，同时保留否定、人称和核心词的专项诊断；不支持“只要变短就一定正确”。

## 剩余问题的排查顺序

第一是输入单位与模型任务匹配。公开实现按带英文的单样本组织数据；当前把多句连续段落一次交给句子模型，是额外的诊断条件。C001末句遗漏及上述单句恢复，说明句界值得优先处理。保留完整动作，先用人工句界建立可用上限，再实现自然停顿／语义边界检测；不能恢复成机械1秒切片，也不能因为手部短暂停顿就切断静态手形。

第二是语义保真。C008的否定和人称、C002的角色、C003的物体和数字、C006的颜色都不能当成无害改写。优化需要针对这些差异采集并标注，而非只看英文流畅或整体词汇重合。C004、C005、C007还出现原文没有的具体内容，后处理润色可能掩盖问题，不能代替视觉识别。

第三是视觉特征及域适配。8段均没有人体检测丢失／多人帧，手部平均点位分约0.858–0.920，说明没有明显“整个人未找到”的故障，但点位分不是手形语义准确率。细手形、方向和非手工信号是否被充分表达仍需看关键点叠加；当前证据不能唯一归因于RTMW、姿态编码或mT5某一模块。先做有效单句和自采域验证，再决定是否需要更强手部／面部或RGB特征。

## 自采简单语句如何验证改善

第一轮建议选10条高频日常表达，必须含肯定／否定、人称或需求物品的对照，如I understand／I don't understand、ready／not ready、需要帮助／不需要帮助、想喝水／其他需求。先由熟练ASL复核完整动作和实际英文，避免初学者把英语词序逐词拼成手势。短表达不硬拖长，但必须包含完整开始、结束及必要非手工信号。

先确定训练、验证、最终测试签者，再采集。6人方案可从3位预定训练签者各录10条、2场次，共60段试采；人数不足时缩减，不提前使用最终测试签者来凑数，详见 [建库方案](../dataset-plan.md)。自采手机环境、未见签者和动作熟练度带来的变化可能抵消简化句子的收益，必须单独记录。

推荐比较冻结基座与轻量适配：保持RTMW及姿态骨干冻结，按需要训练姿态到语言投影层及mT5 LoRA，混合获准的How2Sign train回放，由验证集选模型。LoRA减少可训练参数，其作用和限制见 [Hugging Face官方说明](https://huggingface.co/docs/peft/main/en/conceptual_guides/lora)；这不构成本项目效果保证。只在同一独立评估设计下确认语义提升且关键错误未增加后采用。

评估至少分别给出完整句义通过情况、否定／人称／核心物品／数字错误、未支持或无手语输入的误生成与接受覆盖。chrF／BLEU可作辅助，不用高词面相似度掩盖don't丢失。保留同词表新组合与留出签者结果，不能只在重复拍摄的训练句子上宣布已泛化。

如果句库仅用于存储或显示，当前checkpoint不会自动改变；真正的改善需要视频—英文配对数据进入适配，或有明确验证的识别方案。场景限制可以帮助确定支持范围，不能把不确定视频强制映射成最接近的常用句来制造高正确率。

## 性能另行优化

8段视频共101.892秒，片段处理合计258.221秒，其中解码／点位232.878秒，约90.2%；生成25.180秒。模型在同一进程只加载一次并复用，当前性能瓶颈主要在CPU点位抽取。后续提速应针对点位与流水线做实际硬件对照，并同时检查语义损失；本轮不是实时延迟或15秒目标验收。

当前最具体的下一步是：先做10条完整简单ASL句子的冻结基线与已知句界对照，再用经过核验的自采train做小规模适配，并在留出签者上量化提升。无需先改模型权重来美化这8段，也没有承诺未来会达到某个百分比。本次原8个输入、参考、输出和权重保持不变。
