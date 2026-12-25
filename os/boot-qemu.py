"""Interrupt U-Boot, load the newly built uImage and attach the terminal."""
import sys
import pexpect

child = pexpect.spawn(sys.argv[1], sys.argv[2:], timeout=60)
try:
    child.logfile_read = sys.stdout.buffer
    child.expect_exact(b'Device(s) found')
    child.sendline(b'ccccc')
    child.expect_exact(b'=>')
    child.sendline(b'tftpboot uImage')
    child.expect_exact(b'Bytes transferred')
    child.expect_exact(b'=>')
    child.sendline(b'bootm')
    child.logfile_read = None
    if sys.stdin.isatty():
        child.interact()
    else:
        child.logfile_read = sys.stdout.buffer
        child.expect(pexpect.EOF, timeout=None)
finally:
    child.close(force=True)
