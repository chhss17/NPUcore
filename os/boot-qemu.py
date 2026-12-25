"""Boot the LS2K kernel via U-Boot TFTP without modifying the firmware."""
import os
from pathlib import Path
import shutil
import sys
import tempfile

import pexpect

root = Path(__file__).resolve().parents[1]
board = root / "util/qemu-2k1000"
candidates = [
    board / "tmp/qemu/bin/qemu-system-loongarch64",
    root / "util/qemu/bin/qemu-system-loongarch64",
]
qemu = os.getenv("QEMU_LS2K") or next(
    (str(path) for path in candidates if os.access(path, os.X_OK)), None
)
if not qemu:
    sys.exit("Set QEMU_LS2K to a QEMU binary supporting -M ls2k or run make qemu-download")

with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    shutil.copyfile(board / "gz/u-boot-with-spl.bin", work / "bios")
    # U-Boot probes USB and SATA before fetching the kernel.
    for name, size in (("usb", 32 << 20), ("sata", 2 << 30)):
        with (work / name).open("wb") as disk:
            disk.truncate(size)
    args = [
        "-M", "ls2k", "-serial", "stdio", "-display", "none",
        "-drive", "if=pflash,file=bios,format=raw", "-m", "1024",
        "-device", "usb-kbd,bus=usb-bus.0", "-device", "usb-tablet,bus=usb-bus.0",
        "-device", "usb-storage,drive=udisk",
        "-drive", "if=none,id=udisk,file=usb,format=raw",
        "-drive", "file=sata,format=raw", "-smp", "threads=1",
        "-net", "nic", "-net", f"user,restrict=on,net=192.168.1.2/24,tftp={root}/easy-fs-fuse",
    ]
    env = dict(os.environ, DEBUG_UNALIGN="1", DEBUG_GMAC_PHYAD="0",
               DEBUG_MYNAND="cs=0,id=0x2cda", DEBUG_MYSPIFLASH="gd25q128")
    child = pexpect.spawn(qemu, args, cwd=tmp, env=env, timeout=60)
    try:
        child.logfile_read = sys.stdout.buffer
        child.expect_exact(b"Device(s) found")
        child.sendline(b"ccccc")
        child.expect_exact(b"=>")
        child.sendline(b"tftpboot uImage")
        child.expect_exact(b"Bytes transferred")
        child.expect_exact(b"=>")
        child.sendline(b"bootm")
        if sys.stdin.isatty():
            child.logfile_read = None
            child.interact()
        else:
            child.expect(pexpect.EOF, timeout=None)
    finally:
        child.close(force=True)
    if child.exitstatus:
        sys.exit(child.exitstatus)
