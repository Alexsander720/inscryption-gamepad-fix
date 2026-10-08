"""Общие функции установщика (только стандартная библиотека): правка SerializedFile Unity и бинарная дельта."""
import hashlib, struct, zlib

ENTRY = {21: struct.Struct("<qIIi"), 22: struct.Struct("<qqIi")}


def md5(path_or_bytes):
    h = hashlib.md5()
    if isinstance(path_or_bytes, (bytes, bytearray)):
        h.update(path_or_bytes)
    else:
        with open(path_or_bytes, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 22), b""):
                h.update(chunk)
    return h.hexdigest()


def header(buf):
    """(версия, смещение данных). v21 — Unity 2019 (ПК), v22 — Unity 2021 (Linux)."""
    ver = struct.unpack_from(">I", buf, 8)[0]
    if buf[16] != 0:
        raise ValueError("big-endian файл не поддерживается")
    if ver == 21:
        return ver, struct.unpack_from(">I", buf, 12)[0]
    if ver == 22:
        return ver, struct.unpack_from(">q", buf, 32)[0]
    raise ValueError(f"неизвестная версия SerializedFile {ver}")


def splice(buf, table_off, count, new_data):
    """Заменяет данные объектов {path_id: bytes}, сдвигает остальные и правит таблицу объектов."""
    ver, data_off = header(buf)
    entry = ENTRY[ver]
    entries = [list(entry.unpack_from(buf, table_off + i * entry.size)) for i in range(count)]
    ids = {e[0] for e in entries}
    missing = set(new_data) - ids
    if missing:
        raise ValueError(f"в таблице нет объектов {sorted(missing)}")
    out = bytearray(buf)
    shift = 0
    for i in sorted(range(count), key=lambda i: entries[i][1]):
        e = entries[i]
        e[1] += shift
        if e[0] in new_data:
            nd = new_data[e[0]]
            delta = len(nd) - e[2]
            pad = (-delta) % 8
            a = data_off + e[1]
            out[a:a + e[2]] = nd + bytes(pad)
            e[2] = len(nd)
            shift += delta + pad
    for i, e in enumerate(entries):
        entry.pack_into(out, table_off + i * entry.size, *e)
    if ver == 21:
        struct.pack_into(">I", out, 4, len(out))
    else:
        struct.pack_into(">q", out, 24, len(out))
    return bytes(out)


def apply_edits(buf, table_off, count, edits):
    """edits: {path_id: (offset, delete_len, insert_bytes)} — правка внутри данных объекта (без хранения самих данных игры)."""
    ver, data_off = header(buf)
    entry = ENTRY[ver]
    new_data = {}
    for i in range(count):
        pid, start, size, _ = entry.unpack_from(buf, table_off + i * entry.size)
        if pid in edits:
            off, dl, ins = edits[pid]
            obj = buf[data_off + start:data_off + start + size]
            new_data[pid] = obj[:off] + ins + obj[off + dl:]
    if set(new_data) != set(edits):
        raise ValueError("не все объекты найдены")
    return splice(buf, table_off, count, new_data)
