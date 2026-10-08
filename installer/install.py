#!/usr/bin/env python3
"""Inscryption Gamepad Fix — установщик (Windows и Steam Deck/Linux). Только стандартная библиотека Python 3.

  python install.py                установить (игра ищется сама)
  python install.py --game ПУТЬ    папка Inscryption (где Inscryption.exe или Inscryption.x86_64)
  python install.py --restore      вернуть оригинальные файлы
  python install.py --check        только проверить, подходит ли версия игры

Файлы игры не распространяются: оригиналы правятся на месте, бэкапы лежат рядом (*.gamepad_bak).
"""
import json, os, re, shutil, stat, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ggpatch as G

BAK = ".gamepad_bak"
APPID = "1092790"


def fail(msg):
    print("\nОШИБКА:", msg)
    print("Ничего не изменено." if "частично" not in msg else "")
    wait_exit(1)


def wait_exit(code=0):
    if sys.platform == "win32" and sys.stdin and sys.stdin.isatty() is False:
        pass
    try:
        if os.environ.get("GGPATCH_NOPAUSE") is None and sys.stdout.isatty():
            input("\nНажмите Enter, чтобы закрыть...")
    except EOFError:
        pass
    sys.exit(code)


def steam_libraries():
    roots = []
    if sys.platform == "win32":
        for env in ("ProgramFiles(x86)", "ProgramFiles"):
            if os.environ.get(env):
                roots.append(os.path.join(os.environ[env], "Steam"))
        try:
            import winreg
            for hive, key in ((winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam"),
                              (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam")):
                try:
                    with winreg.OpenKey(hive, key) as k:
                        for name in ("SteamPath", "InstallPath"):
                            try:
                                roots.append(winreg.QueryValueEx(k, name)[0])
                            except OSError:
                                pass
                except OSError:
                    pass
        except ImportError:
            pass
    else:
        home = os.path.expanduser("~")
        roots += [os.path.join(home, ".local/share/Steam"), os.path.join(home, ".steam/steam"),
                  os.path.join(home, ".var/app/com.valvesoftware.Steam/.local/share/Steam")]
    libs = []
    for r in roots:
        r = os.path.normpath(r)
        if os.path.isdir(r):
            libs.append(r)
            vdf = os.path.join(r, "steamapps", "libraryfolders.vdf")
            if os.path.isfile(vdf):
                text = open(vdf, encoding="utf-8", errors="replace").read()
                for m in re.finditer(r'"path"\s+"([^"]+)"', text):
                    libs.append(os.path.normpath(m.group(1).replace("\\\\", "\\")))
    seen, out = set(), []
    for l in libs:
        if l not in seen:
            seen.add(l)
            out.append(l)
    return out


def find_game(explicit):
    if explicit:
        return os.path.normpath(explicit)
    for lib in steam_libraries():
        p = os.path.join(lib, "steamapps", "common", "Inscryption")
        if os.path.isdir(os.path.join(p, "Inscryption_Data")):
            return p
    fail("Игра Inscryption не найдена. Укажите папку: python install.py --game \"путь/к/Inscryption\"")


def detect_platform(game):
    if os.path.exists(os.path.join(game, "UnityPlayer.so")) or os.path.exists(os.path.join(game, "Inscryption.x86_64")):
        if sys.platform != "win32":
            return "linux"
    if os.path.exists(os.path.join(game, "UnityPlayer.dll")):
        return "windows"
    fail("Не удалось определить платформу игры.")


def buildid(game):
    acf = os.path.normpath(os.path.join(game, "..", "..", f"appmanifest_{APPID}.acf"))
    try:
        m = re.search(r'"buildid"\s+"(\d+)"', open(acf, encoding="utf-8", errors="replace").read())
        return m.group(1) if m else None
    except OSError:
        return None


def state_of(path, orig_md5, new_md5):
    h = G.md5(path)
    return "orig" if h == orig_md5 else "patched" if h == new_md5 else "other"


def collect(game, man):
    data = os.path.join(game, "Inscryption_Data")
    files = {name: (os.path.join(data, name), a["md5_orig"], a["md5_new"]) for name, a in man["assets"].items()}
    asm = man["assembly"]
    files["Managed/Assembly-CSharp.dll"] = (os.path.join(data, "Managed", "Assembly-CSharp.dll"), asm["md5_orig"], asm["md5_new"])
    return data, files


def restore(game):
    data = os.path.join(game, "Inscryption_Data")
    n = 0
    for root, _, names in os.walk(data):
        for f in names:
            if f.endswith(BAK):
                orig = os.path.join(root, f[:-len(BAK)])
                shutil.copy2(os.path.join(root, f), orig)
                os.remove(os.path.join(root, f))
                print("восстановлен", os.path.relpath(orig, data))
                n += 1
    nav = os.path.join(data, "Managed", "InscryptionGamepadNav.dll")
    if os.path.exists(nav):
        os.remove(nav)
    print(f"Готово, файлов восстановлено: {n}." if n else "Нечего восстанавливать (патч не установлен).")


def install(game, check_only):
    platform = detect_platform(game)
    man = json.load(open(os.path.join(HERE, "payload", platform, "manifest.json"), encoding="utf-8"))
    bid = buildid(game)
    print(f"Игра: {game}\nПлатформа: {platform}, сборка Steam: {bid or 'не определена'} (патч рассчитан на {man['buildid']})")
    data, files = collect(game, man)
    states = {}
    for name, (path, o, n) in files.items():
        if not os.path.exists(path):
            fail(f"Нет файла {name}. Игра установлена не полностью?")
        states[name] = state_of(path, o, n)
    bad = [k for k, v in states.items() if v == "other"]
    if bad:
        fail("Файлы игры не совпадают с версией, под которую сделан патч (вышло обновление игры или файлы изменены другим модом):\n  "
             + "\n  ".join(bad) + f"\nСборка у вас: {bid}, нужна: {man['buildid']}.\n"
             "Попробуйте в Steam: Свойства → Установленные файлы → Проверить целостность, потом установите снова.")
    if all(v == "patched" for v in states.values()) and os.path.exists(os.path.join(data, "Managed", "InscryptionGamepadNav.dll")):
        print("\nПатч уже установлен. Ничего делать не нужно.")
        return
    print("\nВерсия игры подходит.")
    if check_only:
        return
    if sys.platform != "win32":
        r = subprocess.run(["pgrep", "-f", "Inscryption.x86_64"], capture_output=True)
        if r.returncode == 0:
            fail("Игра запущена. Закройте Inscryption и повторите.")
    else:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Inscryption.exe"], capture_output=True, text=True)
        if "Inscryption.exe" in (r.stdout or ""):
            fail("Игра запущена. Закройте Inscryption и повторите.")

    # 1) ассеты: чистим только то, что ещё не пропатчено
    for name, a in man["assets"].items():
        path = files[name][0]
        if states[name] == "patched":
            continue
        buf = open(path, "rb").read()
        new = G.apply_edits(buf, a["table"], a["count"], {int(k): (v[0], v[1], bytes.fromhex(v[2])) for k, v in a["edits"].items()})
        if G.md5(new) != a["md5_new"]:
            fail(f"Внутренняя проверка {name} не прошла. Файл не тронут.")
        if not os.path.exists(path + BAK):
            shutil.copy2(path, path + BAK)
        tmp = path + ".tmp"
        open(tmp, "wb").write(new)
        os.replace(tmp, path)
        print("пропатчен", name)

    # 2) навигатор + вызов в Assembly-CSharp
    managed = os.path.join(data, "Managed")
    asm = man["assembly"]
    shutil.copy2(os.path.join(HERE, "payload", platform, asm["nav"]), os.path.join(managed, "InscryptionGamepadNav.dll"))
    if states["Managed/Assembly-CSharp.dll"] != "patched":
        tool = os.path.join(HERE, "payload", platform, "AsmPatcher.exe" if platform == "windows" else "AsmPatcher")
        if platform == "linux":
            os.chmod(tool, os.stat(tool).st_mode | stat.S_IXUSR)
        r = subprocess.run([tool, managed, os.path.join(managed, "InscryptionGamepadNav.dll")], capture_output=True)
        if r.returncode != 0:
            fail("Не удалось пропатчить Assembly-CSharp.dll (частично установлено — выполните --restore).\n" + (r.stderr or b"").decode("utf-8", "replace"))
        print("пропатчен Assembly-CSharp.dll")
    if G.md5(os.path.join(managed, "Assembly-CSharp.dll")) != asm["md5_new"]:
        fail("Итоговая проверка Assembly-CSharp.dll не прошла (частично установлено — выполните --restore).")
    print("\nГотово. Запустите игру. На Steam Deck выберите для игры раскладку «Геймпад» (см. руководство).")


def main():
    args = sys.argv[1:]
    game = None
    if "--game" in args:
        game = args[args.index("--game") + 1]
    game = find_game(game)
    if "--restore" in args:
        restore(game)
    else:
        install(game, "--check" in args)
    wait_exit(0)


if __name__ == "__main__":
    main()
