"""Собирает полезную нагрузку установщика из оригиналов (*.gamepad_bak) и пропатченных файлов.
Результат — manifest.json + маленькие файлы; сами файлы игры НЕ копируются (только патч и наш DLL)."""
import json, os, struct, sys
sys.stdout.reconfigure(encoding="utf-8")
import UnityPy
import ggpatch as G

ASSETS = ["level0", "level1", "level2", "level3", "level4", "level5", "resources.assets"]
BAK = ".gamepad_bak"

PLATFORMS = {
    "windows": r"E:/SteamLibrary/steamapps/common/Inscryption",
    "linux": r"E:/Scripts/InscryptionGamepad/deck_game",
}
OUT = r"E:/Scripts/InscryptionGamepad/installer/payload"
BUILDID = "8988081"


def table_offset(buf, first):
    ver, data_off = G.header(buf)
    needle = G.ENTRY[ver].pack(first.path_id, first.byte_start - data_off, first.byte_size, 0)[:-4]
    pos = buf.find(needle, 20, data_off)
    if pos < 0:
        raise RuntimeError("таблица объектов не найдена")
    return pos


def build(platform, game):
    data = os.path.join(game, "Inscryption_Data")
    out = os.path.join(OUT, platform)
    os.makedirs(out, exist_ok=True)
    manifest = {"platform": platform, "buildid": BUILDID, "assets": {}}
    for name in ASSETS:
        orig_path, new_path = os.path.join(data, name + BAK), os.path.join(data, name)
        orig = open(orig_path, "rb").read()
        new = open(new_path, "rb").read()
        eo = UnityPy.load(orig_path)
        en = UnityPy.load(new_path)
        oo = list(eo.objects)
        on = {o.path_id: o for o in en.objects}
        changed = {}
        for o in oo:
            raw_new = on[o.path_id].get_raw_data()
            if o.get_raw_data() != raw_new:
                changed[o.path_id] = raw_new
        table = table_offset(orig, oo[0])
        orig_objs = {o.path_id: o.get_raw_data() for o in oo}
        edits = {}
        for pid, raw_new in changed.items():
            ro = orig_objs[pid]
            p = 0
            while p < min(len(ro), len(raw_new)) and ro[p] == raw_new[p]:
                p += 1
            s = 0
            while s < min(len(ro), len(raw_new)) - p and ro[-1 - s] == raw_new[-1 - s]:
                s += 1
            edits[pid] = (p, len(ro) - p - s, raw_new[p:len(raw_new) - s])
        rebuilt = G.apply_edits(orig, table, len(oo), edits)
        if rebuilt != new:
            raise SystemExit(f"{platform}/{name}: пересборка не совпала с пропатченным файлом")
        manifest["assets"][name] = {
            "md5_orig": G.md5(orig), "md5_new": G.md5(new), "table": table, "count": len(oo),
            "edits": {str(k): [v[0], v[1], v[2].hex()] for k, v in edits.items()},
        }
        print(platform, name, "ok, объектов изменено:", len(changed))
    managed = os.path.join(data, "Managed")
    asm_orig = open(os.path.join(managed, "Assembly-CSharp.dll" + BAK), "rb").read()
    asm_new = open(os.path.join(managed, "Assembly-CSharp.dll"), "rb").read()
    nav = open(os.path.join(managed, "InscryptionGamepadNav.dll"), "rb").read()
    open(os.path.join(out, "InscryptionGamepadNav.dll"), "wb").write(nav)
    manifest["assembly"] = {"md5_orig": G.md5(asm_orig), "md5_new": G.md5(asm_new),
                            "nav": "InscryptionGamepadNav.dll", "md5_nav": G.md5(nav)}
    print(platform, "Assembly-CSharp ok")
    json.dump(manifest, open(os.path.join(out, "manifest.json"), "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    for p, g in PLATFORMS.items():
        build(p, g)
