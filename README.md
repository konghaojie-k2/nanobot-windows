# Nanobot Windows 一键安装包

## 项目说明

基于 [HKUDS/nanobot](https://github.com/HKUDS/nanobot) 项目的 Windows 一键安装版本，提供图形化配置界面和系统托盘。

## 功能特性

- ✅ **一键运行**：双击 `Nanobot.exe` 即可
- ✅ **系统托盘**：右下角托盘图标，查看状态/启动/停止
- ✅ **图形化配置**：本地 Web 界面配置大模型和飞书
- ✅ **智能启动**：首次配置打开网页，已有配置直接运行
- ✅ **大模型支持**：阿里云百炼、DeepSeek、Moonshot、智谱 AI、通义千问、SiliconFlow、OpenRouter、OpenAI、Anthropic、Azure
- ✅ **飞书集成**：支持飞书机器人配置
- ✅ **对话功能**：保留完整对话能力
- ✅ **本地源码**：包含完整 nanobot 源码，无需网络即可运行

## 快速开始

### 方式一：直接运行（推荐）

双击 `Nanobot.exe` 即可运行：
- 首次：自动打开配置页面
- 已有配置：直接显示托盘图标

### 方式二：打包成 EXE

```bash
# 运行打包脚本
build.bat
```

## 使用方法

### 1. 系统托盘（推荐）

双击 `Nanobot.exe` 启动后，右下角显示托盘图标：
- 右键点击托盘 → "启动 Nanobot" 启动服务
- 右键点击托盘 → "打开配置页面" 修改配置
- 右键点击托盘 → "查看日志" 查看运行日志
- 右键点击托盘 → "退出" 完全关闭

### 2. 配置界面

首次运行会自动打开配置页面：
- 设置 LLM 提供商和 API Key
- 配置飞书机器人（可选）
- 保存后自动启动

### 3. 直接运行模式

使用 `--run` 参数直接启动 nanobot（跳过配置界面）：

```bash
Nanobot.exe --run
```

## 配置说明

### 1. 大模型配置

| 提供商 | 说明 | 获取地址 |
|--------|------|----------|
| 阿里云百炼 | 推荐，Qwen3/GLM5/Kimi | [bailian.console.aliyun.com](https://bailian.console.aliyun.com) |
| DeepSeek | 国产大模型 | [platform.deepseek.com](https://platform.deepseek.com) |
| Moonshot | Kimi | [platform.moonshot.cn](https://platform.moonshot.cn) |
| 智谱 AI | GLM 系列 | [open.bigmodel.cn](https://open.bigmodel.cn) |
| 通义千问 | Qwen 系列 | [dashscope.console.aliyun.com](https://dashscope.console.aliyun.com) |
| SiliconFlow | 聚合 API | [cloud.siliconflow.cn](https://cloud.siliconflow.cn) |
| OpenRouter | 聚合 API | [openrouter.ai/keys](https://openrouter.ai/keys) |
| OpenAI | GPT-4o | [platform.openai.com](https://platform.openai.com) |
| Anthropic | Claude 系列 | [console.anthropic.com](https://console.anthropic.com) |
| Azure | Azure OpenAI | [portal.azure.com](https://portal.azure.com) |

### 2. 飞书配置

1. 访问 [飞书开放平台](https://open.feishu.cn/app)
2. 创建应用 → 启用 Bot 能力
3. 添加权限：`im:message`, `im:message.p2p_msg:readonly`
4. 添加事件：`im.message.receive_v1`
5. 获取 App ID 和 App Secret

## 文件结构

```
nanobot-windows/
├── install.bat           # 安装/运行脚本
├── build.bat             # 打包成 EXE
├── Nanobot.exe           # 打包后的可执行文件 (打包后生成)
├── nanobot_src/          # nanobot 源码（本地）
│   ├── nanobot/          # 核心代码
│   ├── bridge/           # 桥接代码
│   └── pyproject.toml
├── config_ui/
│   ├── server.py         # Flask 配置服务器
│   ├── pyinstaller.spec # 打包配置
│   └── templates/
│       └── index.html    # 配置页面
└── README.md
```

> **注意**：`Nanobot.exe` 和 `nanobot_src/` 目录较大，已提交到仓库。如需自行打包，可参考 `build.bat`。

## 日志位置

运行时日志保存在：`%USERPROFILE%\.nanobot\logs\nanobot.log`

## 许可证

MIT License - 与 nanobot 项目一致
