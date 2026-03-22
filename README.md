<div align="center">

<img src="https://raw.githubusercontent.com/HKUDS/nanobot/main/nanobot_logo.png" alt="Nanobot" width="400">

# 🤖 Nanobot Windows 一键安装版

**超轻量级个人 AI 助手 — Windows 原生体验**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/HKUDS/nanobot/blob/main/LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/HKUDS/nanobot?style=flat)](https://github.com/HKUDS/nanobot)

> 基于 [HKUDS/nanobot](https://github.com/HKUDS/nanobot)（35k+ ⭐）的 Windows 原生版，
> 配备图形化配置界面 + 系统托盘 + 一键安装程序。

</div>

---

## ✨ 功能特性

| 功能 | 说明 |
|------|------|
| ⚡ **一键安装** | 双击 `install.bat`，浏览器打开配置界面，完成！ |
| 🖥 **图形配置** | 本地 Web 界面，配置大模型 + 飞书机器人 |
| 🟢 **系统托盘** | 最小化到托盘，后台运行，右键菜单 |
| 🔔 **托盘通知** | 启动/运行状态通知 |
| 📋 **实时日志** | 内置日志查看器，实时刷新 |
| 📦 **EXE 打包** | 一键打包成独立可执行文件，双击运行 |
| 🧩 **多渠道** | 飞书 / Telegram / Discord / WhatsApp 等 |
| 🤖 **多模型** | OpenRouter / DeepSeek / OpenAI / Claude / Moonshot / Azure |

---

## 🚀 快速开始

### 方式一：安装向导（推荐新手）

```bash
# 1. 下载并解压本项目
# 2. 双击运行 install.bat
install.bat
```

浏览器会自动打开配置界面，按指引完成设置。

### 方式二：打包成 EXE

```bash
# 先运行 install.bat 安装依赖
install.bat

# 再运行打包
build.bat
```

打包后生成 `Nanobot.exe`，双击即可运行。

### 方式三：完整安装程序（需要 Inno Setup）

```bash
# 1. 安装 Inno Setup 6: https://jrsoftware.org/isinfo.php
# 2. 编译 setup.iss
iscc setup.iss
```

生成 `installer/NanobotSetup-0.1.4.exe`，可分发给其他用户。

---

## 📸 界面预览

```
┌─────────────────────────────────────────┐
│  🤖 Nanobot          [🌙] [🔄]          │
├──────────┬──────────┬───────────────────┤
│ 版本     │ 状态     │ 运行时长           │
│ 0.1.4    │ ● 运行中  │ 2小时 34分         │
├──────────┴──────────┴───────────────────┤
│ ⚙️ 配置  📱 飞书  🚀 启动  📋 日志       │
├─────────────────────────────────────────┤
│  🧠 选择大模型提供商                     │
│  ┌────────┐ ┌────────┐ ┌────────┐      │
│  │ 🌐     │ │ 🔷     │ │ 🔵     │      │
│  │OpenRouter│ DeepSeek│ OpenAI  │      │
│  │ ⭐推荐  │ │ 💰低价  │ │ GPT-4o │      │
│  └────────┘ └────────┘ └────────┘      │
│                                         │
│  API Key: [••••••••••••••••••••••]     │
│  模型:    [Claude Opus 4.5      ▼]      │
│                                         │
│       [ 💾 保存配置 → ]                  │
└─────────────────────────────────────────┘
```

---

## 🧠 大模型配置

| 提供商 | 说明 | 获取地址 |
|--------|------|----------|
| 🌐 **OpenRouter** | ⭐推荐，支持 100+ 模型，有免费额度 | [openrouter.ai/keys](https://openrouter.ai/keys) |
| 🔷 DeepSeek | 国产大模型，价格低 | [platform.deepseek.com](https://platform.deepseek.com) |
| 🔵 OpenAI | GPT-4o, GPT-4o Mini | [platform.openai.com](https://platform.openai.com) |
| 🟣 Anthropic | Claude 系列 | [console.anthropic.com](https://console.anthropic.com) |
| 🌙 Moonshot | Kimi 系列 | [platform.moonshot.cn](https://platform.moonshot.cn) |
| ☁️ Azure OpenAI | 企业版 | Azure Portal |

---

## 📱 飞书机器人配置

1. 访问 [飞书开放平台](https://open.feishu.cn/app) 创建应用
2. 启用 **Bot** 能力
3. 添加权限：`im:message`, `im:message.p2p_msg:readonly`
4. 添加事件：`im.message.receive_v1`
5. 在配置界面填写 **App ID** 和 **App Secret**

---

## 🗂 文件结构

```
nanobot-windows/
├── install.bat           # 一键安装脚本（自动打开浏览器配置）
├── build.bat             # PyInstaller 打包脚本
├── setup.iss             # Inno Setup 安装程序源码
├── Nanobot.exe           # 打包后的可执行文件（打包后生成）
└── config_ui/
    ├── server.py        # Flask 配置服务器 + 托盘管理
    ├── pyinstaller.spec  # PyInstaller 配置
    └── templates/
        └── index.html    # Web 配置界面（响应式 + 深色模式）
```

---

## 🔧 与原版 nanobot 的区别

| 对比项 | 原版 nanobot | Windows 版 |
|--------|-------------|-----------|
| 安装方式 | 命令行 pip install | 双击 install.bat |
| 配置方式 | 修改 JSON 文件 | 图形界面点点点 |
| 系统托盘 | 无 | ✅ 有 |
| Windows 打包 | 手动 PyInstaller | ✅ 一键 build.bat |
| 安装程序 | 无 | ✅ setup.iss |

---

## 🆕 更新日志

### v0.1.4（2026-03-22）
- 🆕 全新深色模式配置界面
- 🆕 系统托盘支持（后台运行 + 右键菜单）
- 🆕 实时日志查看器（自动刷新）
- 🆕 版本更新检测
- 🆕 进程状态 + 运行时长监控
- 🐛 修复 install.bat 阻塞窗口问题
- 🐛 修复打包模式资源路径问题
- ✨ 支持 100+ 模型（通过 OpenRouter）

---

## 许可证

MIT License — 与 [HKUDS/nanobot](https://github.com/HKUDS/nanobot) 项目一致
