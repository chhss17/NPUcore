.PHONY: all run build clean gdb
all run:
	$(MAKE) -C os all

build gdb:
	$(MAKE) -C os $@

clean:
	$(MAKE) -C os clean
	@rm -f util/qemu/qemu.log util/qemu-2k1000/qemu.log util/qemu-2k1000/gz/qemu.log
	@rm -rf os/__pycache__ user/__pycache__
