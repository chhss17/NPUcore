fn main() {
    // The assembler's .incbin dependency is invisible to Cargo.
    println!("cargo:rerun-if-changed=../easy-fs-fuse/impact-fat32.img");
    println!("cargo:rerun-if-changed=src/linker.in.ld");
}
