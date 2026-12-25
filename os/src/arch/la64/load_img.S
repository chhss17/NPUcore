    .section .data
    .global simg
    .global eimg
    .align 12
simg:
    .incbin "../easy-fs-fuse/impact-fat32.img"
eimg:
    .align 12