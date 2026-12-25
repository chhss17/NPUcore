fn main() {
    // Cargo cannot discover files read by the assembler's .incbin directive.
    println!("cargo:rerun-if-changed=../easy-fs-fuse/rootfs-ubifs-ze.img");
    println!("cargo:rerun-if-changed=src/linker.in.ld");
}
