.PHONY: all run build clean gdb
all run:
	$(MAKE) -C os all

build clean gdb:
	$(MAKE) -C os $@
