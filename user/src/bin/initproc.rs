#![no_std]
#![no_main]
use user_lib::{exec, exit, fork, shutdown, waitpid};

#[no_mangle]
#[link_section = ".text.entry"]
pub extern "C" fn _start() -> ! {
    exit(main());
}

#[no_mangle]
fn main() -> i32 {
    let path = "/bin/bash\0";
    let environ = [
        "SHELL=/bash\0".as_ptr(),
        "PWD=/\0".as_ptr(),
        "LOGNAME=root\0".as_ptr(),
        "MOTD_SHOWN=pam\0".as_ptr(),
        "HOME=/root\0".as_ptr(),
        "LANG=C.UTF-8\0".as_ptr(),
        "TERM=vt220\0".as_ptr(),
        "USER=root\0".as_ptr(),
        "SHLVL=0\0".as_ptr(),
        "OLDPWD=/root\0".as_ptr(),
        "PS1=\x1b[1m\x1b[32mNPUCore\x1b[0m:\x1b[1m\x1b[34m\\w\x1b[0m\\$ \0".as_ptr(),
        "_=/bin/bash\0".as_ptr(),
        "PATH=/:/bin\0".as_ptr(),
        "LD_LIBRARY_PATH=/\0".as_ptr(),
        core::ptr::null(),
    ];
    let mut exit_code: i32 = 0;
    let pid = fork();
    if pid == 0 {
        // 只启动bash
        let errno = exec(path, &[path.as_ptr(), core::ptr::null()], &environ);
        user_lib::println!("initproc failed to execute /bin/bash (errno {})", errno);
        exit(127);
    } else {
        waitpid(pid as usize, &mut exit_code);
    }
    shutdown();
    0
}
