.PHONY: all run gdb clean
all run gdb:
	$(MAKE) -C os $@

clean:
	$(MAKE) -C os clean
	@rm -f util/qemu/qemu.log util/qemu-2k1000/qemu.log util/qemu-2k1000/gz/qemu.log
	@rm -rf os/__pycache__ user/__pycache__

qemu-download:
	mkdir -p util/qemu-2k1000/tmp
	cd util/qemu-2k1000/tmp && wget https://github.com/LoongsonLab/2k1000-materials/releases/download/qemu-static-20240401/qemu-static-20240401.tar.xz
	cd util/qemu-2k1000/tmp && tar xavf qemu-static-20240401.tar.xz
	rm -rf util/qemu-2k1000/tmp/qemu-static-20240401.tar.xz
	rm -rf util/qemu-2k1000/tmp/qemu/2k1000
	rm -rf util/qemu-2k1000/tmp/qemu/runqemu
	rm -rf util/qemu-2k1000/tmp/qemu/README.md
	rm -rf util/qemu-2k1000/tmp/qemu/include
	rm -rf util/qemu-2k1000/tmp/qemu/var
	mkdir -p easy-fs-fuse
	sudo chmod 777 easy-fs-fuse/
	chmod +x util/mkimage
	chmod +x util/qemu-2k1000/gz/runqemu2k1000
	chmod +x util/qemu-2k1000/tmp/qemu/bin/qemu-system-loongarch64
