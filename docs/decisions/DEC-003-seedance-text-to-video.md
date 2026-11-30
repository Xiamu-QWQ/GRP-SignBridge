# DEC-003 接入 Seedance 文字生视频

> 记录原有 Seedance 接口。当前工作台的「Text → Video」改用 [DEC-004 本机 ASL 动画](DEC-004-local-asl-avatar.md)，旧接口仍供已有调用使用。

日期为 2026-11-27。Web 及算法/API 组待复核。接入由用户提出，团队复核及真实账号联调待完成。

工作台的 **Text → Video** 使用 Seedance 生成通用视频。生成手语动作的语言准确性尚待验证。点击 **Generate video** 后，服务只把输入框内的提示词和生成规格传给所配置的方舟服务。点击 **Add to conversation** 只在当前工作台添加文字。请用公开或虚构提示词测试；摄像头、上传视频及此前的对话记录不进入 Seedance 请求。

## 本地运行

在启动服务器的终端设置以下变量。API Key 在本机输入，`.env.example` 仅供查看变量名。

| 变量 | 值 |
| --- | --- |
| `ARK_API_KEY` | 方舟控制台的 API Key |
| `SEEDANCE_MODEL` | 账号已开通并支持所选规格的 Seedance Model ID 或 Endpoint ID，例如火山方舟的 `doubao-seedance-2-0-260128` |
| `SEEDANCE_PROVIDER` | 默认 `volcengine`（火山方舟中国站）。BytePlus 国际站用 `byteplus`，并配套使用其账号和模型 ID |

已安装本地 ASL 环境时，配置上述变量后运行 `npm run studio` 即可。若有旧服务占端口，先关闭后再用新配置启动。只测 Seedance 时，在项目根目录执行以下 macOS 命令，按提示输入自己的 Key 和模型 ID。

```zsh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r api/requirements-video-only.txt
read -rs 'ARK_API_KEY?Ark API Key: '
printf '\n'
read -r 'SEEDANCE_MODEL?Seedance Model or Endpoint ID: '
export ARK_API_KEY SEEDANCE_MODEL
SIGNBRIDGE_VIDEO_ONLY=1 .venv/bin/python -m api.server
```

打开 [本机工作台](http://127.0.0.1:4173/#/studio)，切换 **Text → Video** 并输入场景。默认输出为 5 秒、720p、16:9 的无声视频。结果可在工作台播放，也可通过 **Open video** 打开服务商临时链接。提交可能计费。界面停止轮询或离开工作台时，已提交的云任务仍可继续；可在提供商控制台查询。

## 同源接口

| 请求 | 返回 |
| --- | --- |
| `GET /api/v2/video-generations/status` | `{ "available": true }` 表示配置齐全，账号权限在提交时由方舟校验 |
| `POST /api/v2/video-generations` | 接收 `{ "prompt": "…" }`，去除首尾空白后长度须为 1–500 字符，成功返回 HTTP 202 和 `{ "id": "…" }` |
| `GET /api/v2/video-generations/{id}` | 返回任务 ID、状态、安全的错误提示以及成功时的临时 HTTPS 视频地址 |

提供商状态为 `queued`、`running`、`succeeded`、`failed`、`cancelled` 或 `expired`。提交无需传图片、音频或视频。服务端持有 Key，浏览器轮询本机接口，拿到视频链接后由浏览器读取。查询中断后可用 **Check task again** 继续查同一任务。本接口面向本机工作台。

[火山方舟创建任务](https://docs.volcengine.com/docs/ark/create-video-generation-task-api?lang=zh) · [火山方舟查询任务](https://docs.volcengine.com/docs/ark/get-video-generation-task-api?lang=zh) · [BytePlus 创建任务](https://docs.byteplus.com/en/docs/ModelArk/create-video-generation-task-api)
