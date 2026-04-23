# DeepFlow v8.3

一个基于 Streamlit 的本地多功能工具，支持：

- 文本智能润色
- 视频下载与转录
- 批量视频转文字
- 批量视频转 MP3

当前版本已将单文件脚本重构为分层目录结构，便于维护、扩展和排障。

## 运行环境

推荐使用你已经创建好的 `sensevoice` conda 环境：

```powershell
conda activate sensevoice
```

推荐 Python 版本：

- Python 3.12

## 安装依赖

```powershell
pip install -r requirements.txt
```

如果你需要 GPU 版 PyTorch，可以按你的 CUDA 环境单独安装，例如：

```powershell
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

## 启动方式

在项目根目录执行：

```powershell
streamlit run Batch_Video2RagFile.py
```

如果要让局域网其他电脑访问：

```powershell
streamlit run Batch_Video2RagFile.py --server.address 0.0.0.0 --server.port 8501
```

然后在其他电脑访问：

```text
http://运行程序电脑的局域网IP:8501
```

## 目录结构

```text
Batch_Video2RagFile/
├─ Batch_Video2RagFile.py        # Streamlit 启动入口
├─ requirements.txt              # 项目依赖
├─ README.md                     # 项目说明
└─ app/
   ├─ main.py                    # 应用装配与路由分发
   ├─ config.py                  # 页面配置、环境引导、全局样式
   ├─ constants.py               # 模式常量、Prompt 预设、默认值
   ├─ models.py                  # 页面侧边栏状态模型
   ├─ services/
   │  ├─ runtime.py              # 设备检测
   │  ├─ transcription.py        # SenseVoice 转录服务
   │  └─ media.py                # 下载、文件扫描、保存、转 MP3
   ├─ utils/
   │  └─ text.py                 # 文本切分、URL 提取、文件名清洗
   └─ ui/
      ├─ components.py           # 公共 UI 组件
      ├─ sidebar.py              # 侧边栏渲染
      └─ pages/
         ├─ text_polish.py       # 文本智能润色页
         ├─ video_download.py    # 视频下载与转录页
         ├─ batch_transcribe.py  # 批量视频转文字页
         └─ batch_mp3.py         # 批量视频转 MP3 页
```

## 功能说明

### 1. 文本智能润色

支持输入任意文本，通过兼容 OpenAI SDK 的聊天接口进行：

- 录音稿深度整理
- 通用问答
- 文本润色
- 代码解释
- 会议纪要总结

支持长文本分段处理，并在界面中显示分块进度。

### 2. 视频下载与转录

输入视频链接后，程序可：

- 下载视频
- 下载音频
- 调用本地 SenseVoice 模型转录为文字

### 3. 批量视频转文字

支持两种方式：

- 扫描本地目录中的视频文件
- 直接选择多个 `.mp4` 文件

程序会串行逐个转录，并为每个文件生成一个 `.txt` 文字稿。

输出文件名格式：

```text
YYYY-MM-DD+标题.txt
```

### 4. 批量视频转 MP3

支持两种方式：

- 扫描本地目录中的视频文件
- 直接选择多个视频文件

程序会逐个提取音频并生成同名 `.mp3` 文件。

## 已吸收的启动稳定性改进

这次重构已经吸收了上次“程序能编译但前端连不上 / Streamlit 页面卡在 Connecting”的教训，主要做了这些改进：

### 1. 增加了 OpenMP 冲突兼容处理

在应用启动阶段设置了：

```python
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
```

这能缓解 Windows 下 `torch / funasr / OpenMP` 的底层库冲突。

### 2. 重依赖改为延迟加载

现在不会在脚本顶层一次性导入所有重库，而是在真正用到时才加载：

- `torch`
- `funasr`
- `zhconv`
- `yt_dlp`

这样做的好处是：

- 首屏更容易先起来
- 某个重依赖出问题时，不会在页面初始化阶段就把整个应用拖死
- 更接近你那个“能正常运行的附件版本”的稳定启动方式

### 3. 主入口变薄

现在入口文件只负责调用 `run_app()`，不会在顶层堆大量业务逻辑，降低了初始化阶段的复杂度。

## 仍需注意的外部问题

即使代码已经改进，下面这些问题依然可能导致页面打不开，但它们不属于程序架构本身：

- 用另一台电脑访问时，错误地输入了 `localhost:8501`
- Windows 防火墙拦截了 8501 端口
- 浏览器缓存了旧的 Streamlit 前端资源
- 启动程序的不是你预期的 conda 环境

## 常见问题

### 1. 页面一直显示 Connecting to Streamlit server

优先检查：

- 当前命令是否在 `sensevoice` 环境里执行
- 运行程序的电脑本机能否打开 `http://localhost:8501`
- 如果是另一台电脑访问，是否使用了正确的局域网 IP

### 2. 提示未检测到 ffmpeg

批量转 MP3 功能依赖 `ffmpeg`，需要先安装并加入系统 `PATH`。

### 3. 第一次转录很慢

第一次使用 SenseVoice 时，通常会下载模型或初始化缓存，属于正常现象。
