#!/usr/bin/env python3
"""
Nanobot Windows 配置服务器
- Flask Web 配置界面
- 系统托盘支持（后台运行）
- 实时日志查看
- nanobot 进程管理
"""
import os
import sys
import json
import socket
import subprocess
import threading
import time
import logging
import re
import urllib.request
import urllib.error
from pathlib import Path
from functools import lru_cache

try:
    from flask import Flask, render_template, request, jsonify, Response
    import werkzeug.serving
    werkzeug.serving.WSGIRequestHandler.protocol_version = "HTTP/1.1"
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "flask", "-q"])
    from flask import Flask, render_template, request, jsonify, Response

# ─── 全局配置 ───────────────────────────────────────────
APP = Flask(__name__, template_folder="templates")
APP.config["JSON_AS_ASCII"] = False

CONFIG_DIR  = Path.home() / ".nanobot"
CONFIG_FILE = CONFIG_DIR / "config.json"
LOG_DIR     = CONFIG_DIR / "logs"
LOG_FILE    = LOG_DIR / "nanobot.log"
PID_FILE    = CONFIG_DIR / "nanobot.pid"

NANOBOT_PROCESS = None   # 全局 nanobot 进程
STOP_EVENT      = threading.Event()
TRAY_READY      = threading.Event()   # 托盘已初始化信号

# ─── 日志配置 ───────────────────────────────────────────
LOG_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("nanobot-win")


# ─── 工具函数 ───────────────────────────────────────────
def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def load_json(path, default=None):
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.warning("load_json failed %s: %s", path, e)
    return default if default is not None else {}


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_resource_path(relative_path: str) -> Path:
    """
    兼容开发模式 和 PyInstaller 打包模式。
    PyInstaller 下 _MEIPASS == sys._MEIPASS，
    开发模式下文件直接存在于脚本同级的 templates/ 下。
    """
    base = Path(sys._MEIPASS) if hasattr(sys, "_MEIPASS") else Path(__file__).parent
    return base / relative_path


def get_templates_path() -> Path:
    return get_resource_path("templates")


def get_nanobot_executable():
    """返回 nanobot 的 python -m nanobot 命令前缀。"""
    return [sys.executable, "-m", "nanobot"]


# ─── 配置文件读写 ───────────────────────────────────────
def load_config() -> dict:
    return load_json(CONFIG_FILE, {})


def save_config(data: dict):
    save_json(CONFIG_FILE, data)


def get_display_config() -> dict:
    """返回前端需要的配置（隐藏敏感字段）。"""
    config = load_config()
    result = {
        "model":          "anthropic/claude-opus-4-5",
        "feishu":         {"enabled": False},
        "nanobotVersion": get_nanobot_version(),
        "logFile":        str(LOG_FILE),
    }

    providers = config.get("providers", {})
    for name, pdata in providers.items():
        if isinstance(pdata, dict) and pdata.get("apiKey"):
            result["provider"] = name
            result["apiKey"]   = pdata.get("apiKey", "")
            break

    agents = config.get("agents", {})
    defaults = agents.get("defaults", {}) if isinstance(agents, dict) else {}
    model = defaults.get("model")
    if model:
        result["model"] = model

    feishu = config.get("channels", {}).get("feishu", {})
    if feishu:
        result["feishu"] = {
            "enabled":           feishu.get("enabled", False),
            "appId":             feishu.get("appId", ""),
            "appSecret":         "****" if feishu.get("appSecret") else "",
            "verificationToken": feishu.get("verificationToken", ""),
            "encryptKey":        feishu.get("encryptKey", ""),
            "allowFrom":         ",".join(feishu.get("allowFrom", [])),
            "mention":           feishu.get("groupPolicy") != "open",
        }

    return result


def get_nanobot_version() -> str:
    try:
        r = subprocess.run(
            [sys.executable, "-m", "nanobot", "--version"],
            capture_output=True, text=True, timeout=10,
        )
        return r.stdout.strip() or r.stderr.strip() or "unknown"
    except Exception:
        return "未安装"


# ─── nanobot 进程管理 ──────────────────────────────────
def is_nanobot_running() -> bool:
    global NANOBOT_PROCESS
    if NANOBOT_PROCESS is None:
        return False
    return NANOBOT_PROCESS.poll() is None


def start_nanobot(mode: str = "gateway") -> tuple[bool, str]:
    global NANOBOT_PROCESS

    if is_nanobot_running():
        return False, "Nanobot 已在运行中"

    # 确保 nanobot-ai 已安装
    try:
        subprocess.run(
            [sys.executable, "-c", "import nanobot"],
            capture_output=True, check=True,
        )
    except Exception:
        logger.info("安装 nanobot-ai ...")
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "nanobot-ai", "-q"],
            capture_output=True,
        )

    cmd = get_nanobot_executable() + [mode]
    logger.info("启动命令: %s", " ".join(cmd))

    try:
        NANOBOT_PROCESS = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            cwd=str(Path.home()),
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
        # 异步重定向 stdout 到日志文件
        threading.Thread(
            target=_stream_log,
            args=(NANOBOT_PROCESS.stdout, LOG_FILE),
            daemon=True,
        ).start()

        # 写 PID
        save_json(PID_FILE, {"pid": NANOBOT_PROCESS.pid, "mode": mode, "start": time.time()})
        logger.info("Nanobot 已启动 (PID=%s, mode=%s)", NANOBOT_PROCESS.pid, mode)
        return True, f"Nanobot 已启动 (PID={NANOBOT_PROCESS.pid})"
    except Exception as e:
        logger.error("启动失败: %s", e)
        return False, str(e)


def stop_nanobot() -> tuple[bool, str]:
    global NANOBOT_PROCESS
    if not is_nanobot_running():
        return False, "Nanobot 未运行"
    try:
        NANOBOT_PROCESS.terminate()
        NANOBOT_PROCESS.wait(timeout=10)
        NANOBOT_PROCESS = None
        if PID_FILE.exists():
            PID_FILE.unlink()
        logger.info("Nanobot 已停止")
        return True, "Nanobot 已停止"
    except Exception as e:
        logger.error("停止失败: %s", e)
        return False, str(e)


def _stream_log(stdout, log_path: Path):
    """把 nanobot 的 stdout 实时写入日志文件。"""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    try:
        with open(log_path, "a", encoding="utf-8", buffering=1) as f:
            for line in iter(stdout.readline, ""):
                if not line:
                    break
                f.write(line)
                f.flush()
    except Exception as e:
        logger.error("日志写入失败: %s", e)


# ─── Flask 路由 ────────────────────────────────────────
APP.template_folder = str(get_templates_path())


@APP.route("/")
def index():
    return render_template("index.html")


@APP.route("/api/config")
def api_config():
    return jsonify(get_display_config())


@APP.route("/api/save-config", methods=["POST"])
def api_save_config():
    data    = request.json or {}
    cfg     = load_config()

    provider = data.get("provider", "")
    api_key  = data.get("apiKey", "")
    model    = data.get("model", "anthropic/claude-opus-4-5")

    # 构造 provider 配置（与 nanobot/openclaw.json 格式一致）
    if provider in ("openrouter", "openai", "anthropic", "deepseek", "moonshot", "azure"):
        extra = {}
        if provider == "azure":
            extra["endpoint"] = data.get("azureEndpoint", "")
        cfg["providers"] = {provider: {k: v for k, v in {"apiKey": api_key, **extra}.items() if v}}
    else:
        return jsonify({"success": False, "error": f"不支持的 provider: {provider}"}), 400

    cfg.setdefault("agents", {}).setdefault("defaults", {})["model"] = model
    save_config(cfg)
    logger.info("配置已保存: provider=%s, model=%s", provider, model)
    return jsonify({"success": True})


@APP.route("/api/save-feishu", methods=["POST"])
def api_save_feishu():
    data = request.json or {}
    cfg  = load_config()
    cfg.setdefault("channels", {})["feishu"] = {
        "enabled":           data.get("enabled", False),
        "appId":             data.get("appId", ""),
        "appSecret":         data.get("appSecret", ""),
        "verificationToken": data.get("verificationToken", ""),
        "encryptKey":        data.get("encryptKey", ""),
        "allowFrom": (
            [x.strip() for x in data.get("allowFrom", "").split(",") if x.strip()]
            or ["*"]
        ),
        "groupPolicy": "mention" if data.get("mention") else "open",
    }
    save_config(cfg)
    logger.info("飞书配置已保存: enabled=%s", data.get("enabled"))
    return jsonify({"success": True})


@APP.route("/api/start", methods=["POST"])
def api_start():
    mode = (request.json or {}).get("mode", "gateway")
    ok, msg = start_nanobot(mode)
    return jsonify({"success": ok, "message": msg})


@APP.route("/api/stop", methods=["POST"])
def api_stop():
    ok, msg = stop_nanobot()
    return jsonify({"success": ok, "message": msg})


@APP.route("/api/status")
def api_status():
    return jsonify({
        "running": is_nanobot_running(),
        "pid":     NANOBOT_PROCESS.pid if is_nanobot_running() else None,
        "uptime":  (
            round(time.time() - PID_FILE.stat().st_mtime)
            if PID_FILE.exists() and is_nanobot_running() else None
        ),
    })


@APP.route("/api/log")
def api_log():
    """实时日志流（Server-Sent Events）。"""
    lines = int(request.args.get("lines", 200))
    log_data = ""
    if LOG_FILE.exists():
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                all_lines = f.readlines()
                log_data  = "".join(all_lines[-lines:])
        except Exception:
            log_data = f"[无法读取日志文件: {LOG_FILE}]"

    def generate():
        yield f"data: {json.dumps(log_data, ensure_ascii=False)}\n\n"
        # 后续用轮询方式更新（简单可靠）
    return Response(generate(), mimetype="text/event-stream")


@APP.route("/api/log/read")
def api_log_read():
    """读取日志文件最新 N 行。"""
    lines  = int(request.args.get("lines", 300))
    offset = int(request.args.get("offset", 0))
    log_data = ""
    has_more = False
    if LOG_FILE.exists():
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                all_lines = f.readlines()
            total     = len(all_lines)
            start     = max(0, total - lines - offset)
            log_data  = "".join(all_lines[start:total - offset]) if offset else "".join(all_lines[-lines:])
            has_more  = total > lines + offset
        except Exception as e:
            log_data = f"[无法读取日志: {e}]"
    return jsonify({"log": log_data, "hasMore": has_more})


@APP.route("/api/check-update")
def api_check_update():
    """检查 nanobot 是否有更新。"""
    try:
        req = urllib.request.Request(
            "https://pypi.org/pypi/nanobot-ai/json",
            headers={"User-Agent": "Nanobot-Windows-Setup"},
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data   = json.loads(resp.read())
            latest = data["info"]["version"]
        current = get_nanobot_version()
        return jsonify({"current": current, "latest": latest, "update": latest != current})
    except Exception as e:
        return jsonify({"error": str(e)})


# ─── 系统托盘 ──────────────────────────────────────────
def _run_tray():
    """在独立线程中运行系统托盘。"""
    try:
        import tkinter as tk
        from PIL import Image, ImageDraw
    except ImportError:
        logger.warning("缺少托盘依赖，跳过系统托盘")
        return

    # 创建托盘图标（用 PIL 画一个简单图标）
    icon_img = Image.new("RGB", (64, 64), color=(102, 126, 234))
    draw = ImageDraw.Draw(icon_img)
    draw.ellipse([8, 8, 56, 56], fill=(255, 255, 255))
    draw.text((18, 20), "NB", fill=(102, 126, 234))

    # 保存临时图标
    icon_path = Path(LOG_DIR) / "tray_icon.png"
    icon_img.save(icon_path)

    root = tk.Tk()
    root.withdraw()   # 不显示主窗口
    root.protocol("WM_DELETE_WINDOW", lambda: None)  # 忽略关闭按钮

    import pystray
    from pystray import MenuItem as MI, Menu

    def on_open(icon, item):
        # 打开配置页面
        import webbrowser
        webbrowser.open(f"http://localhost:{PORT}")

    def on_start(icon, item):
        if not is_nanobot_running():
            start_nanobot("gateway")

    def on_stop(icon, item):
        stop_nanobot()

    def on_quit(icon, item):
        stop_nanobot()
        icon.stop()
        STOP_EVENT.set()
        root.quit()

    menu = Menu(
        MI("⚙️  打开配置界面", on_open),
        MI("▶️  启动 Nanobot",   on_start),
        MI("⏹  停止 Nanobot",    on_stop),
        MI("─────────────", lambda _: None, enabled=False),
        MI("❌ 退出", on_quit),
    )

    icon = pystray.Icon("nanobot", icon_path, "Nanobot AI 助手", menu)
    TRAY_READY.set()
    logger.info("系统托盘已就绪")
    icon.run()


# ─── 启动 ──────────────────────────────────────────────
if __name__ == "__main__":
    # 安装托盘依赖
    for pkg, imp in [("pystray", "pystray"), ("Pillow", "PIL")]:
        try:
            __import__(imp)
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", pkg, "-q"])

    PORT = find_free_port()

    # 启动托盘线程
    tray_thread = threading.Thread(target=_run_tray, daemon=True)
    tray_thread.start()
    TRAY_READY.wait()  # 等托盘真正就绪

    logger.info("=" * 50)
    logger.info("Nanobot Windows 配置向导启动中...")
    logger.info("请在浏览器打开: http://localhost:%s", PORT)
    logger.info("按 Ctrl+C 可停止服务")
    logger.info("=" * 50)

    print()
    print(f"  ╔══════════════════════════════════════════════════╗")
    print(f"  ║         🤖 Nanobot Windows 配置向导             ║")
    print(f"  ╠══════════════════════════════════════════════════╣")
    print(f"  ║                                                  ║")
    print(f"  ║   浏览器自动打开: http://localhost:{PORT}         ║")
    print(f"  ║                                                  ║")
    print(f"  ║   关闭此窗口不会停止 Nanobot                     ║")
    print(f"  ║   （Nanobot 会在后台继续运行）                   ║")
    print(f"  ║                                                  ║")
    print(f"  ╚══════════════════════════════════════════════════╝")
    print()

    try:
        APP.run(
            host="0.0.0.0",
            port=PORT,
            debug=False,
            threaded=True,
            use_reloader=False,
        )
    except KeyboardInterrupt:
        logger.info("收到中断信号，停止服务...")
    finally:
        stop_nanobot()
        STOP_EVENT.set()
        logger.info("服务已停止")
