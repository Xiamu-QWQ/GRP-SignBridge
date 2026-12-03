# DEC-004 本机英文转 2D ASL 动画

工作台的 **Text → Video** 使用本机词条匹配和动作渲染。英文短语先匹配动作词库，优先选择现成的多词条目（例如 `thank you`），再按输入顺序拼接动作并渲染为无声 H.264 MP4。无法匹配的词明确返回给用户。当前没有完整 ASL 语法、语境或非手部语法标记，输出需要核对。**Sign → Text** 继续使用独立的 ASL 模型。

没有完整短语动作时，系统先用本机 NLTK 英文词性模型分析上下文，再检查「主语 + `am/is/are`（或缩写）+ 形容词短语或带限定词的名词短语」，并验证主谓一致。匹配时省略系动词和表语开头的 `a/an`。对 `bored` 这样的分词，使用系动词和程度修饰词构造额外上下文，判断是否有形容词用法。

简单否定句保留 `NOT`，例如 `I don't understand` → `I NOT UNDERSTAND`。部分以疑问词开头的系动词疑问句会保留疑问词，例如 `Where is the bathroom?` → `BATHROOM WHERE`。一般疑问句仍保留原词序查库，虚拟人没有专门的疑问表情。进行时及无法判定的结构仍按原词序查库。词性模型可能误判歧义句，生成覆盖仍取决于动作库。

输入可包含中英文标点、引号和连写词。连写词先查完整动作词条（如 `thankyou` 匹配 `thank you`），再尝试按主语与系动词恢复句型（如 `iamcalm`），其余输入用最少的动作词条拆分。无法唯一拆分时保留原输入并提示缺词。逗号可以出现在肯定句内或句间，如 `I am happy, thankyou!`。问号允许明确的疑问词规则，避免整句套入陈述句规则。

## 本地运行

常见聊天缩写可直接匹配已有动作。例如 `thx` → `THANK YOU`、`plz` → `PLEASE`、`idk` → `I NOT KNOW`。缩写按整个英文词匹配，现成的同名动作优先。

`npm run setup` 会从 [固定上游版本](https://github.com/AndreaUnali/SignBridge/tree/ea3dd5fd01af978622aad4a0747842a013b80c83) 获取并校验 1,917 个动作文件，再把分支自带的 [HUNGRY 姿态](../../recognition/avatar_poses/README.md) 合并到同一个仓外 `<SIGNBRIDGE_RUNTIME>/sign-production/Pose`，安装后共 1,918 个动作。已有环境会复用通过校验的上游动作。使用 `SIGNBRIDGE_POSES` 指定自定义动作库时，工作台也会自动查找分支自带的动作。

个人补充动作可保存到 Git 忽略的 `outputs/local-asl-poses/`。工作台启动时会加载符合现有格式的 30 fps 姿态 JSON，按文件名匹配缺少的词，同名时优先使用已安装的主库，其次是分支自带的动作。

安装程序也会下载并校验 [NLTK 英文词性模型](https://github.com/nltk/nltk_data/blob/gh-pages/packages/taggers/averaged_perceptron_tagger_eng.xml)，放入仓外 `<SIGNBRIDGE_RUNTIME>/sign-production/`。已有旧版运行环境需重新执行一次 `npm run setup`。

运行 `npm run studio`，在工作台切换 **Text → Video**，输入 `I am hungry` 或 `Thank you`，点击 **Generate video**。可在页面播放或下载 MP4。输入和临时输出在本机处理，服务完成响应后由浏览器管理视频。上游动作由安装程序获取，分支自带动作的来源和条款见[动作来源](../../recognition/avatar_poses/README.md)。

## API 契约

| 方法 | 路径 | 行为 |
| --- | --- | --- |
| GET | `/api/v2/asl-videos/status` | 报告本机渲染器、动作库和英文词性模型是否就绪 |
| POST | `/api/v2/asl-videos` | 接收 `{"text":"Thank you"}`，同步返回 `video/mp4` |

接口仅供本机同源工作台使用，支持最多 500 字符、16 个动作和 18 秒视频。同一时间最多渲染一条。词库缺词返回 422，渲染忙返回 429，依赖或数据未就绪返回 503。更新见 [OpenAPI](../../contracts/openapi-v2.json)。接口和语言范围由 Web 与算法/API 组复核，动作数据来源与覆盖由数据组复核。
