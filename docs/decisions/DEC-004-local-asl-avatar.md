# DEC-004 本机英文转 2D ASL 动画

工作台的 **Text → Video** 使用本机词条匹配和动作渲染。英文短语先匹配动作词库，优先选择现成的多词条目（例如 `thank you`），再按输入顺序拼接动作并渲染为无声 H.264 MP4。无法匹配的词明确返回给用户。当前没有完整 ASL 语法、语境或非手部语法标记，输出需要核对。**Sign → Text** 继续使用独立的 ASL 模型。

没有完整短语动作时，词库查找前会转换一组明确的英文肯定句型，例如 `I am happy` → `I HAPPY`、`I'm fine` → `I FINE`、`I am a student` → `I STUDENT`。规则只覆盖主语代词加 `am/is/are`（或缩写）和列明的状态词或带冠词的身份词。否定句、疑问句、进行时和复杂句仍沿用原有词库匹配。生成仍依赖各词的动作文件，缺词会报错。

输入可包含中英文标点、引号和连写词。连写词先查完整动作词条（如 `thankyou` 匹配 `thank you`），再尝试用最少的动作词条拆分。无法唯一拆分时保留原输入并提示缺词。逗号可以出现在肯定句内或句间，如 `I am happy, thankyou!`；问号保护整句，避免疑问句套入肯定句规则。

## 本地运行

从 [固定上游版本](https://github.com/AndreaUnali/SignBridge/tree/ea3dd5fd01af978622aad4a0747842a013b80c83) 下载源码包。把其中的 `Pose/` 保留在批准的仓外位置。启动时可用 `SIGNBRIDGE_POSES` 指向该目录。程序也识别 `<SIGNBRIDGE_RUNTIME>/sign-production/Pose` 和 Mac 下载目录中的 `~/Downloads/SignBridge-main/Pose`。启动现有 Python 环境无需安装新的包，动画由 NumPy、OpenCV 和现有 FFmpeg 编码器生成。

运行 `npm run studio`，在工作台切换 **Text → Video**，输入 `Thank you`，点击 **Generate video**。可在页面播放或下载 MP4。输入和临时输出在本机处理，服务完成响应后由浏览器管理视频，无云端请求。动作数据来源及使用条款参见 [WLASL](https://dxli94.github.io/WLASL/)，不随本仓再分发。

## API 契约

| 方法 | 路径 | 行为 |
| --- | --- | --- |
| GET | `/api/v2/asl-videos/status` | 报告此版本的本机渲染器和动作库是否可用 |
| POST | `/api/v2/asl-videos` | 接收 `{"text":"Thank you"}`，同步返回 `video/mp4` |

接口仅供本机同源工作台使用，支持最多 500 字符、16 个动作和 18 秒视频。同一时间最多渲染一条。词库缺词返回 422，渲染忙返回 429，依赖或数据未就绪返回 503。更新见 [OpenAPI](../../contracts/openapi-v2.json)。接口和语言范围由 Web 与算法/API 组复核，动作数据来源与覆盖由数据组复核。
