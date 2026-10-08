"""Inscryption: включает консольную раскладку геймпада, вшитую в ПК- и Linux-версию.

В Rewired InputManager есть joystick map (category 0, layout 3 "DISABLED") с полной
консольной раскладкой, но игроку она не назначена (_defaultJoystickMaps = []).
Патч добавляет её в _defaultJoystickMaps игрока "Player" и включает компонент
GamepadInputHandler (в сценах он выключен, а без него игра не переходит в режим геймпада).

UnityPy только сериализует один объект; в файл он вклеивается вручную с правкой
таблицы объектов (SerializedFile v21 — ПК/Unity 2019.4, v22 — Linux/Unity 2021.3) — env.file.save() портит файлы этой игры.

  python patch_gamepad.py [путь_к_игре]           — пропатчить (бэкап в *.gamepad_bak)
  python patch_gamepad.py [путь_к_игре] --restore — вернуть оригинал
"""
import os, sys, shutil, struct
sys.stdout.reconfigure(encoding="utf-8")
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

GAME = next((a for a in sys.argv[1:] if not a.startswith("--")),
            r"E:/SteamLibrary/steamapps/common/Inscryption")
DATA = os.path.join(GAME, "Inscryption_Data")
RESTORE = "--restore" in sys.argv
BAK = ".gamepad_bak"
GAMEPAD_MAP = {"_enabled": 1, "_categoryId": 0, "_layoutId": 3}
def layout(buf):
    """(версия, смещение данных, struct записи таблицы, начало метаданных) для SerializedFile v21/v22."""
    ver = struct.unpack_from(">I", buf, 8)[0]
    if ver == 21 and buf[16] == 0:
        return ver, struct.unpack_from(">I", buf, 12)[0], struct.Struct("<qIIi"), 20
    if ver == 22 and buf[16] == 0:
        # v22: 64-битные fileSize/dataOffset после старого заголовка, byteStart тоже int64
        return ver, struct.unpack_from(">q", buf, 32)[0], struct.Struct("<qqIi"), 48
    raise RuntimeError(f"неподдерживаемый формат: version={ver}, endian={buf[16]}")


def set_file_size(buf, ver, size):
    if ver == 21:
        struct.pack_into(">I", buf, 4, size)
    else:
        struct.pack_into(">q", buf, 24, size)


def candidate_files():
    for f in sorted(os.listdir(DATA)):
        if f.endswith((".resS", ".resource", BAK)):
            continue
        if f.startswith("level") or f == "resources.assets":
            yield os.path.join(DATA, f)


def splice(buf, objects, new_data):
    """new_data: {path_id: bytes}. Возвращает новый файл."""
    ver, data_off, entry, meta_start = layout(buf)
    first = objects[0]
    needle = entry.pack(first.path_id, first.byte_start - data_off, first.byte_size, 0)[:-4]
    table = buf.find(needle, meta_start, data_off)
    if table < 0:
        raise RuntimeError("таблица объектов не найдена")
    n = len(objects)
    entries = [list(entry.unpack_from(buf, table + i * entry.size)) for i in range(n)]
    for (pid, start, size, _), o in zip(entries, objects):
        if pid != o.path_id or start + data_off != o.byte_start or size != o.byte_size:
            raise RuntimeError("таблица объектов не совпала с UnityPy")
    out = bytearray(buf)
    shift = 0
    # идём по объектам в порядке расположения в файле
    for i in sorted(range(n), key=lambda i: entries[i][1]):
        e = entries[i]
        e[1] += shift
        if e[0] in new_data:
            nd = new_data[e[0]]
            delta = len(nd) - e[2]
            pad = (-delta) % 8  # сохраняем 8-байтное выравнивание следующих объектов
            a = data_off + e[1]
            out[a:a + e[2]] = nd + bytes(pad)
            e[2] = len(nd)
            shift += delta + pad
    for i, e in enumerate(entries):
        entry.pack_into(out, table + i * entry.size, *e)
    set_file_size(out, ver, len(out))
    return bytes(out)


def main():
    if RESTORE:
        for f in candidate_files():
            if os.path.exists(f + BAK):
                shutil.copy2(f + BAK, f)
                os.remove(f + BAK)
                print("восстановлен", os.path.basename(f))
        return

    gens = {}
    patched = 0
    for path in candidate_files():
        src = path + BAK if os.path.exists(path + BAK) else path
        env = UnityPy.load(src)
        objects = list(env.objects)
        managers, handlers = [], []
        for obj in objects:
            if obj.type.name != "MonoBehaviour":
                continue
            try:
                sc = obj.read(check_read=False).m_Script.read()
            except Exception:
                continue
            if (sc.m_Namespace, sc.m_ClassName) == ("Rewired", "InputManager"):
                managers.append(obj)
            elif sc.m_ClassName == "GamepadInputHandler":
                handlers.append(obj)
        if not managers and not handlers:
            continue
        # генератор ставим только после поиска: с ним чтение m_Script у чужих скриптов падает
        unity = env.file.unity_version
        if unity not in gens:
            gens[unity] = TypeTreeGenerator(unity)
            gens[unity].load_local_game(GAME)
        env.typetree_generator = gens[unity]
        new_data = {}
        for obj in managers:
            raw = obj.get_raw_data()
            tree = obj.read_typetree()
            if obj.save_typetree(tree) != raw:
                sys.exit(f"{os.path.basename(path)}: пересборка без изменений не совпала байт-в-байт — стоп")
            changed = False
            ud = tree["_userData"]
            if not any(m["layoutId"] == 3 and m["actionElementMaps"] for m in ud["joystickMaps"]):
                sys.exit(f"{os.path.basename(path)}: нет раскладки геймпада layout 3 — другая версия игры, стоп")
            for p in ud["players"]:
                if p["_name"] == "Player":
                    maps = p["_defaultJoystickMaps"]
                    if not any(m["_layoutId"] == 3 for m in maps):
                        maps.append(dict(GAMEPAD_MAP))
                        changed = True
            if changed:
                new_data[obj.path_id] = obj.save_typetree(tree)
        for obj in handlers:
            raw = obj.get_raw_data()
            tree = obj.read_typetree()
            if obj.save_typetree(tree) != raw:
                sys.exit(f"{os.path.basename(path)}: пересборка GamepadInputHandler не совпала байт-в-байт — стоп")
            if not tree["m_Enabled"]:
                tree["m_Enabled"] = 1
                new_data[obj.path_id] = obj.save_typetree(tree)
        if not new_data:
            continue
        with open(src, "rb") as fh:
            buf = fh.read()
        result = splice(buf, objects, new_data)
        if not os.path.exists(path + BAK):
            shutil.copy2(path, path + BAK)
        with open(path, "wb") as fh:
            fh.write(result)
        patched += 1
        print(f"пропатчен {os.path.basename(path)}: объектов {len(new_data)}, +{len(result) - len(buf)} байт")
    print("готово, файлов:", patched)


if __name__ == "__main__":
    main()
