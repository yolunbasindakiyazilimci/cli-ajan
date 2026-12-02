# -*- coding: utf-8 -*-
"""Yolun Basindaki Yazilimci - CLI Ajan
Kullanici kendi AI API anahtarini girer, terminal uzerinden AI ile konusur.
"""

import os
import sys
import json
import subprocess
import threading
from pathlib import Path

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.markdown import Markdown
    from rich.prompt import Prompt, Confirm
    from rich.table import Table
    from rich import box
    RICH = True
except ImportError:
    RICH = False

APP_NAME = "Yolun Basindaki Yazilimci - CLI Ajan"
VERSION = "1.0"
CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".yby_ajan")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
HISTORY_FILE = os.path.join(CONFIG_DIR, "history.json")

console = Console() if RICH else None


def cprint(text, style=None):
    if RICH and console:
        console.print(text, style=style)
    else:
        print(text)


def cinput(prompt_text):
    if RICH and console:
        return Prompt.ask(prompt_text)
    else:
        return input(prompt_text)


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_config(cfg):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)


def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def save_history(history):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    # Son 50 mesaji tut
    history = history[-50:]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def setup_config():
    cfg = load_config()
    cprint("\n=== YBY CLI Ajan - Ayarlar ===\n", style="bold green")
    cprint("AI API anahtarinizi girin. (OpenAI, Groq, Together vb. OpenAI-uyumlu endpoint)", style="dim")
    cprint("Anahtariniz yalnizca yerel olarak saklanir.\n", style="dim")

    api_key = cinput("API Key")
    if not api_key:
        cprint("API key bos olamaz!", style="bold red")
        return None

    base_url = cinput("Base URL (varsayilan: https://api.openai.com/v1)")
    if not base_url:
        base_url = "https://api.openai.com/v1"

    model = cinput("Model (varsayilan: gpt-4o-mini)")
    if not model:
        model = "gpt-4o-mini"

    cfg = {
        "api_key": api_key,
        "base_url": base_url,
        "model": model,
    }
    save_config(cfg)
    cprint("\nAyarlar kaydedildi!\n", style="bold green")
    return cfg


def get_ai_response(cfg, messages):
    try:
        import urllib.request
        import json as _json

        url = cfg["base_url"].rstrip("/") + "/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {cfg['api_key']}",
        }
        data = {
            "model": cfg["model"],
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 2048,
        }
        body = json.dumps(data).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return result["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Hata: {e}"


def read_file_tool(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read(5000)
        return f"Dosya icerigi ({path}):\n{content}"
    except Exception as e:
        return f"Dosya okunamadi: {e}"


def list_dir_tool(path):
    try:
        entries = os.listdir(path)
        files = []
        dirs = []
        for e in entries:
            full = os.path.join(path, e)
            if os.path.isdir(full):
                dirs.append(e + "/")
            else:
                files.append(e)
        result = f"Klasor: {path}\n"
        result += "Klasorler: " + ", ".join(dirs[:20]) + "\n"
        result += "Dosyalar: " + ", ".join(files[:30]) + "\n"
        return result
    except Exception as e:
        return f"Klasor listelenemedi: {e}"


def run_command_tool(cmd):
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        out = result.stdout[:3000]
        err = result.stderr[:1000]
        return f"Komut: {cmd}\nCikis kodu: {result.returncode}\nStdout: {out}\nStderr: {err}"
    except subprocess.TimeoutExpired:
        return "Komut zaman asimina ugradi (30s)."
    except Exception as e:
        return f"Komut calistirilamadi: {e}"


TOOLS_DESCRIPTION = """
Kullanabilecegin araclar (kullanici izin verirse):
1. read_file <path> - Dosya oku
2. list_dir <path> - Klasor listele
3. run_command <cmd> - Terminal komutu calistir

Arac kullanmak istediginde su formatta yaz:
[TOOL: arac_adi | parametre]
Ornek: [TOOL: read_file | C:\\Users\\semih\\test.txt]
"""

SYSTEM_PROMPT = f"""Sen Yolun Basindaki Yazilimci CLI Ajanisin. Kullaniciya terminal uzerinden yardim ediyorsun.
Turkce konus. Kod yazarken acikla. Kisa ve oz cevap ver.

{TOOLS_DESCRIPTION}

Arac kullanman gerekiyorsa [TOOL: ...] formatini kullan. Kullanici onay verdikten sonra sonucu alacaksin.
"""


def process_tool_calls(response):
    """Yanittaki [TOOL: ...] cagrilanlarini isle."""
    import re
    pattern = r"\[TOOL:\s*(\w+)\s*\|\s*(.+?)\]"
    matches = re.findall(pattern, response)
    results = []
    for tool_name, param in matches:
        param = param.strip()
        if tool_name == "read_file":
            results.append((tool_name, read_file_tool(param)))
        elif tool_name == "list_dir":
            results.append((tool_name, list_dir_tool(param)))
        elif tool_name == "run_command":
            results.append((tool_name, run_command_tool(param)))
        else:
            results.append((tool_name, f"Bilinmeyen arac: {tool_name}"))
    return results


def chat_loop(cfg):
    history = load_history()
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for h in history:
        messages.append(h)

    cprint(f"\n{'='*50}", style="bold green")
    cprint(f"  {APP_NAME} v{VERSION}", style="bold green")
    cprint(f"  Model: {cfg['model']}", style="dim")
    cprint(f"{'='*50}\n", style="bold green")
    cprint("Komutlar: /yardim, /temizle, /ayarlar, /cikis", style="dim")
    cprint("Arac kullanmak icin AI'ya 'su dosyayi oku' gibi isteklerde bulun.\n", style="dim")

    while True:
        try:
            user_input = cinput("[sen]")
        except (KeyboardInterrupt, EOFError):
            cprint("\nCikis yapiliyor...", style="dim")
            break

        if not user_input.strip():
            continue

        # Komutlar
        if user_input.strip().lower() in ("/cikis", "/exit", "/quit"):
            cprint("Gorusuruz!", style="bold green")
            break
        if user_input.strip().lower() in ("/temizle", "/clear"):
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            save_history([])
            cprint("Sohbet temizlendi.", style="dim")
            continue
        if user_input.strip().lower() in ("/ayarlar", "/config"):
            new_cfg = setup_config()
            if new_cfg:
                cfg = new_cfg
            continue
        if user_input.strip().lower() in ("/yardim", "/help"):
            cprint("""
Komutlar:
  /yardim   - Bu yardimi goster
  /temizle  - Sohbet gecmisini temizle
  /ayarlar  - API ayarlarini degistir
  /cikis    - Cikis yap

Arac Kullanimi:
  AI'ya 'C:\\\\test.txt dosyasini oku' gibi isteklerde bulun.
  AI arac kullanmak istediginde onay sorar.
""", style="dim")
            continue

        messages.append({"role": "user", "content": user_input})

        # AI yaniti al
        cprint("\n[ajan] Dusunuyor...", style="dim")
        response = get_ai_response(cfg, messages)

        # Arac cagrilari var mi?
        tool_results = process_tool_calls(response)
        if tool_results:
            # Arac kullanmak istedigini goster
            cprint(f"\nAjan {len(tool_results)} arac kullanmak istiyor:", style="bold yellow")
            for tool_name, result in tool_results:
                cprint(f"  - {tool_name}", style="yellow")
            if RICH:
                proceed = Confirm.ask("Calistirilsin mi?")
            else:
                proceed = input("Calistirilsin mi? (e/h): ").lower() in ("e", "evet", "y", "yes")

            if proceed:
                # Arac sonuclarini mesaja ekle
                tool_output = "\n\n".join([f"[{tn} sonucu]:\n{tr}" for tn, tr in tool_results])
                messages.append({"role": "assistant", "content": response})
                messages.append({"role": "user", "content": f"Arac sonuclari:\n{tool_output}\n\nBu sonuclara gore cevap ver."})
                cprint("\n[ajan] Sonuclar isleniyor...", style="dim")
                response = get_ai_response(cfg, messages)

        # Temiz yanit (tool cagrilari olmadan)
        clean_response = response
        import re
        clean_response = re.sub(r"\[TOOL:\s*\w+\s*\|\s*.+?\]", "", clean_response).strip()

        messages.append({"role": "assistant", "content": clean_response})

        if RICH and console:
            console.print(Panel(Markdown(clean_response), title="Ajan", border_style="green"))
        else:
            cprint(f"\n[ajan] {clean_response}\n")

        save_history(messages[1:])  # system prompt hariç


def main():
    cprint(f"\n{APP_NAME} v{VERSION}", style="bold green")

    cfg = load_config()
    if not cfg or not cfg.get("api_key"):
        cprint("Ilk kullanim - ayarlar yapiliyor...\n", style="dim")
        cfg = setup_config()
        if not cfg:
            cprint("Ayarlar yapilamadi. Cikis.", style="red")
            return

    # Hizli test
    try:
        import urllib.request
        url = cfg["base_url"].rstrip("/") + "/models"
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {cfg['api_key']}"})
        urllib.request.urlopen(req, timeout=10)
    except Exception:
        cprint("Uyari: API baglantisi test edilemedi. Yine de devam ediliyor...", style="yellow")

    chat_loop(cfg)


if __name__ == "__main__":
    main()