#!/bin/bash
# Rebuild just the no_std libraries using installed rust-src, without network access.
set -eu
cd "$(dirname "$0")"
target=loongarch64-unknown-linux-gnu
src="$(rustc --print sysroot)/lib/rustlib/src/rust/library"
if [ ! -d "$src/core" ]; then
    echo "Install rust-src with rustup component add rust-src" >&2
    exit 1
fi
root="$PWD/target/ls2k-sysroot"
lib="$root/lib/rustlib/$target/lib"
key="$(rustc -Vv; sha256sum build-sysroot.sh)"
if [ -f "$root/stamp" ] && [ "$(cat "$root/stamp")" = "$key" ]; then
    exit 0
fi
mkdir -p "$lib"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -R "$src"/{alloc,core,compiler-builtins,portable-simd,stdarch} "$tmp/"
# Exclude std/proc_macro and the unused optional C backend from offline resolution.
sed -i '/^cc = /d;s/\["dep:cc"\]/[]/' "$tmp/compiler-builtins/compiler-builtins/Cargo.toml"
cat > "$tmp/Cargo.toml" <<'TOML'
[workspace]
members = ["alloc", "core", "compiler-builtins/compiler-builtins"]
resolver = "2"
TOML
(
    cd "$tmp"
    RUSTFLAGS="--remap-path-prefix=$tmp=$src -Ctarget-feature=-lsx,-lasx -Crelocation-model=static" \
        cargo build --offline --target-dir target --release --target "$target" -p alloc
)
rm -f "$lib"/*.rlib
cp "$tmp/target/$target/release/deps/"*.rlib "$lib/"
printf '%s\n' "$key" > "$root/stamp"
