#!/usr/bin/env python3
"""Inspect a LineageOS for PC (or similar) ISO 9660 image.

Pure stdlib. Usage:
    python inspect_iso.py path/to/image.iso
"""

from __future__ import annotations

import argparse
import os
import struct
import sys


def decode_a_field(data: bytes) -> str:
    return data.decode("ascii", "replace").strip()


def parse_dir(f, extent: int, size: int, indent: int = 0, max_depth: int = 3):
    """Print a simple ISO 9660 / Rock Ridge directory tree."""
    if indent > max_depth:
        return
    f.seek(extent * 2048)
    data = f.read(size)
    pos = 0
    entries = []
    while pos < len(data):
        reclen = data[pos]
        if reclen == 0:
            pos = ((pos // 2048) + 1) * 2048
            continue
        rec = data[pos : pos + reclen]
        if len(rec) < 34:
            break
        extent_lba = struct.unpack("<I", rec[2:6])[0]
        file_size = struct.unpack("<I", rec[10:14])[0]
        flags = rec[25]
        name_len = rec[32]
        name_raw = rec[33 : 33 + name_len]
        if name_raw in (b"\x00", b"\x01"):
            pos += reclen
            continue
        name = name_raw.decode("ascii", "replace").split(";")[0]
        sua_off = 33 + name_len
        if sua_off % 2 == 1:
            sua_off += 1
        rr_name = None
        p = sua_off
        while p + 4 <= reclen:
            sig = rec[p : p + 2]
            slen = rec[p + 2]
            if slen < 3 or p + slen > reclen:
                break
            if sig == b"NM":
                rr_name = rec[p + 5 : p + slen].decode("utf-8", "replace")
            elif sig == b"ST":
                break
            p += slen
        display = rr_name or name
        is_dir = bool(flags & 2)
        entries.append((is_dir, display, extent_lba, file_size))
        pos += reclen

    entries.sort(key=lambda e: (not e[0], e[1].lower()))
    for is_dir, display, extent_lba, file_size in entries:
        kind = "DIR " if is_dir else "FILE"
        size_s = "" if is_dir else f"{file_size:,}"
        print(f"{'  ' * indent}{kind} {display}  {size_s}")
        if is_dir and indent < max_depth:
            parse_dir(f, extent_lba, file_size, indent + 1, max_depth)


def read_ext4_superblock(f, offset: int) -> None:
    f.seek(offset + 1024)
    sb = f.read(1024)
    if len(sb) < 256:
        print("  (superblock too short)")
        return
    magic = struct.unpack("<H", sb[56:58])[0]
    if magic != 0xEF53:
        print(f"  not ext4 (magic=0x{magic:04x})")
        return
    blocks_count = struct.unpack("<I", sb[4:8])[0]
    log_block_size = struct.unpack("<I", sb[24:28])[0]
    block_size = 1024 << log_block_size
    inodes_count = struct.unpack("<I", sb[0:4])[0]
    uuid = sb[104:120].hex()
    print(f"  ext4 magic=0xEF53 block_size={block_size}")
    print(f"  blocks={blocks_count} total={blocks_count * block_size / 1024**3:.3f} GiB")
    print(f"  inodes={inodes_count} uuid={uuid}")


def find_file(f, root_extent: int, root_size: int, path: str):
    """Find file by simple path like 'boot/grub/grub.cfg' (ISO names)."""
    parts = [p for p in path.split("/") if p]
    ext, sz = root_extent, root_size
    for i, part in enumerate(parts):
        f.seek(ext * 2048)
        data = f.read(sz)
        pos = 0
        found = None
        while pos < len(data):
            reclen = data[pos]
            if reclen == 0:
                pos = ((pos // 2048) + 1) * 2048
                continue
            rec = data[pos : pos + reclen]
            if len(rec) < 34:
                break
            nlen = rec[32]
            name = rec[33 : 33 + nlen].decode("ascii", "replace").split(";")[0]
            if name.upper() == part.upper() or name.upper().replace("_", ".") == part.upper():
                found = (
                    struct.unpack("<I", rec[2:6])[0],
                    struct.unpack("<I", rec[10:14])[0],
                    rec[25],
                )
                break
            pos += reclen
        if not found:
            return None
        ext, sz, flags = found
        if i < len(parts) - 1 and not (flags & 2):
            return None
    return ext, sz


def main() -> int:
    ap = argparse.ArgumentParser(description="Inspect LineageOS PC ISO")
    ap.add_argument("iso", help="path to .iso file")
    ap.add_argument("--depth", type=int, default=3, help="directory tree depth")
    ap.add_argument("--no-tree", action="store_true", help="skip directory tree")
    args = ap.parse_args()

    path = args.iso
    if not os.path.isfile(path):
        print(f"file not found: {path}", file=sys.stderr)
        return 1

    size = os.path.getsize(path)
    print(f"FILE_SIZE_BYTES={size}")
    print(f"FILE_SIZE_GIB={size / 1024**3:.3f}")

    with open(path, "rb") as f:
        f.seek(16 * 2048)
        vd = f.read(2048)
        if vd[1:6] != b"CD001":
            print("Not an ISO 9660 image", file=sys.stderr)
            return 2

        print("\n=== VOLUME DESCRIPTORS ===")
        sector = 16
        root_extent = root_size = None
        while sector < 32:
            f.seek(sector * 2048)
            data = f.read(2048)
            if data[1:6] != b"CD001":
                break
            t = data[0]
            print(f"sector {sector}: type={t}")
            if t == 1:
                print(f"  VOLUME_ID: {decode_a_field(data[40:72])}")
                vol_space = struct.unpack("<I", data[80:84])[0]
                block_size = struct.unpack("<H", data[128:130])[0]
                print(f"  VOL_SPACE_SECTORS: {vol_space} BLOCK_SIZE: {block_size}")
                print(f"  PREPARER: {decode_a_field(data[446:574])}")
                print(f"  CREATED: {decode_a_field(data[813:830])}")
                root_dir = data[156:190]
                root_extent = struct.unpack("<I", root_dir[2:6])[0]
                root_size = struct.unpack("<I", root_dir[10:14])[0]
                print(f"  ROOT_DIR: extent={root_extent} size={root_size}")
            elif t == 0 and data[7:39].split(b"\x00")[0] == b"EL TORITO SPECIFICATION":
                catalog = struct.unpack("<I", data[71:75])[0]
                print(f"  EL_TORITO_CATALOG_LBA: {catalog}")
            elif t == 255:
                break
            sector += 1

        if root_extent is None:
            print("No root directory", file=sys.stderr)
            return 3

        if not args.no_tree:
            print("\n=== DIRECTORY TREE ===")
            parse_dir(f, root_extent, root_size, 0, args.depth)

        found = find_file(f, root_extent, root_size, "boot/grub/grub.cfg")
        if found:
            ext, sz = found
            f.seek(ext * 2048)
            content = f.read(sz).decode("utf-8", "replace")
            print("\n===== /boot/grub/grub.cfg =====")
            print(content)

        print("\n=== lineage/system.img probe ===")
        lineage = find_file(f, root_extent, root_size, "lineage")
        if lineage:
            ext, sz = lineage
            f.seek(ext * 2048)
            data = f.read(sz)
            pos = 0
            while pos < len(data):
                reclen = data[pos]
                if reclen == 0:
                    pos = ((pos // 2048) + 1) * 2048
                    continue
                rec = data[pos : pos + reclen]
                if len(rec) < 34:
                    break
                nlen = rec[32]
                name = rec[33 : 33 + nlen].decode("ascii", "replace").split(";")[0]
                if name.upper().startswith("SYSTEM"):
                    file_ext = struct.unpack("<I", rec[2:6])[0]
                    file_sz = struct.unpack("<I", rec[10:14])[0]
                    print(f"  {name} extent={file_ext} size={file_sz:,}")
                    if file_sz > 1024 * 1024:
                        read_ext4_superblock(f, file_ext * 2048)
                pos += reclen

    print("\nDone.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
