# 组员新电脑：运行完整SignBridge

完整版本包含蓝色前端、摄像头录制/保存/裁剪、FastAPI v2、How2Sign 句子翻译和20 类项目词汇识别。词汇识别代码在 `feat/asl-project-vocabulary`。组员运行 setup 即可从私有 GitHub 安装同一份项目权重，见[词汇安装与验收](project-vocabulary.md)。

## 首次安装与启动

预先安装Node.js 20+（推荐22）、Python3.12、Git、Git LFS和curl，并使用自己的GitHub账号访问私有仓库。建议至少10GB可用磁盘和16GB内存；较小内存设备的表现尚未验证。

```sh
git clone --branch feat/asl-avatar-video --single-branch https://github.com/Xiamu-QWQ/GRP-SignBridge.git
cd GRP-SignBridge
npm run setup
npm run studio
```

以上命令适用于macOS/Linux终端及Windows PowerShell，启动器会选取各平台的Python路径。网页地址：[http://127.0.0.1:4174/#/studio](http://127.0.0.1:4174/#/studio)。工作台就绪后，使用 Translate video 处理自采动作或公开句子。运行期间保持终端打开。

`setup`会创建仓外 `../runtime/unisign-stage-a/.venv`，从 [统一依赖入口](../requirements-runtime.txt) 安装模型和HTTP依赖，拉取 `artifacts/stage-a/` 、`artifacts/vocabulary/` 与 `test_videoSample/` 的Git LFS资源，克隆固定Uni-Sign commit并检查模型/样本哈希。同一个命令会从固定上游版本下载并校验 [2D手语动作原始数据](decisions/DEC-004-local-asl-avatar.md)，安装到仓外运行目录。已有环境可以重复执行；非Python3.12或不完整的环境会保留原状并报错。

普通Linux/Windows电脑默认使用PyTorch2.6 CPU轮子，来源及命令见 [PyTorch官方历史版本](https://pytorch.org/get-started/previous-versions/#v260)。已有满足版本要求的环境不会强制替换为不同构建。CUDA/MPS加速需另做实际验证，基础功能不需要GPU。

首次核心功能资源约2.6GB。大段历史上下文语料不是启动必需项；研究这些素材时再运行 `git lfs pull`，全部 LFS 资产约3.85GB。不要复制他人的虚拟环境、个人上传视频、缓存或私有配置到代码仓。

如果Git LFS在clone时已自动取回所有文件，首次clone会下载约3.85GB；setup会复用这些已下载对象。脚本按需下载时仅拉取核心模型和当前测试样本。

## 确认后端和真实模型工作

```sh
npm run doctor
npm run test:local
```

doctor检查隔离Python3.12、固定依赖及本地原生库导入、完整模型/tokenizer、固定Uni-Sign源码、14段样本和FFmpeg。真实检查使用 [Thank you very much.mp4](<../test_videoSample/Thank you very much.mp4>) 全部42帧调用实际v2 API，输出模型英文与原参考供对照。英文参考不发送给模型；fixture、空输出或抽帧结果无法通过。该检查是功能验证，不能证明所有手语都准确。

未启动服务时，`test:local`会自动启动仅监听localhost的临时服务并在检查后关闭；已运行时复用并保留它。报告与服务日志在仓外 `runtime/smoke-tests/<时间与随机ID>/`。之后用 `npm run studio` 打开用户界面。

界面测试：导入根目录样本直接翻译；摄像头先预览，再点击Start recording，倒计时后做完整手语，保存后裁剪，最后Translate video。录制不请求麦克风。仅 `npm run web` 是静态预览，不能输出真实译文。

## 常见安装问题

| 情况 | 处理方式 |
| --- | --- |
| 没有setup/studio命令 | 检查是否克隆了上面的功能分支；已有仓库先保留本地改动，再fetch并切换分支 |
| 只有Python3.13/3.14 | 另安装Python3.12；本项目固定模型依赖使用3.12 |
| 3.12安装在自定义目录 | 设置 `SIGNBRIDGE_SETUP_PYTHON` 为该Python可执行文件，再运行setup |
| Git LFS命令不存在/模型是几行文本 | 安装Git LFS并用自己的仓库权限登录GitHub，重新执行setup |
| 模型或样本哈希不符 | 先运行setup重新拉取固定资源；不以文本LFS指针代替二进制 |
| 已有环境不完整或Python版本不同 | 用新的仓外 `SIGNBRIDGE_RUNTIME` 目录准备，不覆盖原环境 |
| 4174端口被其他程序占用 | 选择另一个PORT；不会停止其他应用或复用非SignBridge服务 |
| 模型加载失败/Translate不可用 | 看doctor结果和终端日志；界面不会用固定成功句子替代失败 |
| 学校网页无法录制/翻译 | 学校HTTP静态站与本机后端不同；使用localhost完整入口 |

可配置变量：`SIGNBRIDGE_RUNTIME`（仓外环境/源码/缓存）、`SIGNBRIDGE_ASSETS`（公共模型目录）、`SIGNBRIDGE_PYTHON`（已准备好的隔离Python）、`SIGNBRIDGE_SETUP_PYTHON`（创建环境用的Python3.12）、`SIGNBRIDGE_DEVICE`（默认cpu）、`PORT`（studio默认4174）。`.env`不会自动读取；在同一终端设置环境变量，setup/doctor/studio使用一致的配置。

macOS/Linux例子：

```sh
export SIGNBRIDGE_SETUP_PYTHON=/absolute/path/to/python3.12
npm run setup
```

PowerShell例子：

```powershell
$env:SIGNBRIDGE_SETUP_PYTHON = 'C:\path\to\Python312\python.exe'
npm run setup
```

Windows/Linux的路径和CPU安装流程已实现，但没有在对应实体设备完成整模型复现；已在同一台macOS电脑的新克隆和全新环境完成真实HTTP输出，验证范围和证据见 [交付记录](testing/WEB-003-team-reproduction.md)。

## 仓库与部署边界

所有实现和版本清单在GitHub；权重和授权公开视频在Git LFS。Python环境、固定上游checkout、运行缓存及临时上传在每台电脑的仓外目录自动重建，上传文件任务结束后删除。第三方源码不因本项目使用而改变其授权。

此流程是各组员在自己的电脑运行完整系统，localhost链接不访问组长的电脑。学校正式上线仍需单独安排HTTPS后端和访问控制；当前没有自动部署或开放公网。当前不包含自采训练或自动连续字幕。完整架构见 [架构图](architecture.md)，接口见 [v2 API](video-translation-api.md)。
