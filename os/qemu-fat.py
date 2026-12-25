"""Pack NPUcore's embedded LS2K FAT32 image without mounting a host device."""
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

image, apps = map(Path, sys.argv[1:])
user = Path('../user')
tree = {
    'bin': {'bash': user / 'testcases/bin/bash'},
    'etc': {'passwd': b'root:x:0:0:root:/root:/bin/bash\n'},
    'root': {'.bash_history': b''}, 'lib': {}, 'syscall': {},
}
libc = user / 'lib/loongarch64/libc.so'
if libc.exists():
    tree['lib']['libc.so'] = libc
for source in sorted((user / 'src/bin').glob('*.rs')):
    tree[source.stem] = apps / source.stem
for path in sorted((user / 'testcases/pre').iterdir()):
    tree[path.name] = path

image.parent.mkdir(parents=True, exist_ok=True)
with tempfile.NamedTemporaryFile(dir=image.parent) as tmp:
    tmp.truncate(50 * 1024 * 1024)
    subprocess.run(['mkfs.vfat', '-i', '4e505543', '-F', '32', '-S', '2048', '-s', '1', tmp.name], check=True)
    data = bytearray(Path(tmp.name).read_bytes())

sector = 2048
reserved, copies = struct.unpack_from('<HB', data, 14)
fat_size, = struct.unpack_from('<I', data, 36)
first = reserved + copies * fat_size
end = len(data) // sector - first + 2
next_free = 2  # mkfs.fat starts the root directory at cluster 2


def allocate(size):
    global next_free
    if not size:
        return 0
    start = next_free
    next_free += (size + sector - 1) // sector
    if next_free > end:
        raise ValueError('NPUcore FAT image is full')
    for i in range(start, next_free):
        for j in range(copies):
            offset = (reserved + j * fat_size) * sector + i * 4
            struct.pack_into('<I', data, offset, i + 1 if i + 1 < next_free else 0x0fffffff)
    return start


def store(cluster, payload):
    offset = (first + cluster - 2) * sector
    data[offset:offset + len(payload)] = payload


def entry(alias, attr, cluster, size=0):
    return struct.pack('<11sB14xHI', alias.ljust(11), attr, cluster, size)


def long_name(name, alias):
    checksum = 0
    for byte in alias:
        checksum = (((checksum << 7) | (checksum >> 1)) + byte) & 255
    raw = name.encode('utf-16le')
    if len(raw) % 26:
        raw += b'\0\0'
        raw += b'\xff' * (-len(raw) % 26)
    for i in reversed(range(len(raw) // 26)):
        part = raw[i * 26:i * 26 + 26]
        ordinal = i + 1 | (0x40 if (i + 1) * 26 == len(raw) else 0)
        yield struct.pack('<B10sBBB12sH4s', ordinal, part[:10], 15, 0,
                          checksum, part[10:22], 0, part[22:])


def directory(files, parent=None):
    slots = sum(1 + (len(n.encode('utf-16le')) + 25) // 26 for n in files)
    start = allocate(32 * (slots + 1 + (2 if parent is not None else 0)))
    entries = bytearray()
    if parent is not None:
        entries += entry(b'.', 16, start) + entry(b'..', 16, parent)
    for i, (name, item) in enumerate(files.items(), 1):
        if isinstance(item, Path):
            item = ({p.name: p for p in sorted(item.iterdir())}
                    if item.is_dir() else item.read_bytes())
        alias = f'FILE{i:04d}   '.encode()
        for record in long_name(name, alias):
            entries += record
        if isinstance(item, dict):
            entries += entry(alias, 16, directory(item, 0 if start == 2 else start))
        else:
            cluster = allocate(len(item))
            if item:
                store(cluster, item)
            entries += entry(alias, 32, cluster, len(item))
    store(start, entries)
    return start


directory(tree)
for info in (1, 7):
    struct.pack_into('<II', data, info * sector + 488, end - next_free, next_free)
if not image.exists() or image.read_bytes() != data:
    image.write_bytes(data)
