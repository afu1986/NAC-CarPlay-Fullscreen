"""Link the freestanding ARM helper on a Mac without a Linux linker."""
from pathlib import Path
import struct
import sys

source, output = map(Path, sys.argv[1:])
obj = source.read_bytes()
elf = struct.unpack_from("<16sHHIIIIIHHHHHH", obj)
assert elf[0][:7] == b"\x7fELF\x01\x01\x01" and elf[1:3] == (1, 40)
sections = [
    struct.unpack_from("<10I", obj, elf[6] + index * elf[11])
    for index in range(elf[12])
]
strings = sections[elf[13]][4]


def section_name(section):
    start = strings + section[0]
    return obj[start:obj.index(0, start)]


base = 0x10000
binary = bytearray(0x100)
placement = {}
entry = None
for index, section in enumerate(sections):
    name = section_name(section)
    if not name.startswith((b".text", b".rodata")):
        continue
    file_offset, size, alignment = section[4], section[5], section[8]
    binary.extend(bytes(-len(binary) % max(1, alignment)))
    placement[index] = len(binary)
    if name == b".text.start":
        entry = base + len(binary)
    binary.extend(obj[file_offset:file_offset + size])

for section in sections:
    if section[1] != 9 or section[7] not in placement:
        continue
    target = placement[section[7]]
    symbol_table = sections[section[6]][4]
    for offset in range(section[4], section[4] + section[5], 8):
        place, info = struct.unpack_from("<II", obj, offset)
        _, value, _, _, _, symbol_section = struct.unpack_from(
            "<IIIBBH", obj, symbol_table + (info >> 8) * 16
        )
        address = base + placement[symbol_section] + value
        location = target + place
        word, = struct.unpack_from("<I", binary, location)
        kind = info & 255
        if kind == 2:  # R_ARM_ABS32
            word += address
        elif kind in (28, 29):  # R_ARM_CALL or R_ARM_JUMP24
            relative = address - (base + location + 8)
            assert relative % 4 == 0 and -(1 << 25) <= relative < (1 << 25)
            assert (word & 0xFFFFFF) == 0xFFFFFE
            word = (word & 0xFF000000) | ((relative // 4) & 0xFFFFFF)
        else:
            raise SystemExit(f"Unsupported relocation {kind}")
        struct.pack_into("<I", binary, location, word)

assert entry is not None
header = struct.pack(
    "<16sHHIIIIIHHHHHH", b"\x7fELF\x01\x01\x01" + bytes(9), 2, 40, 1, entry,
    52, 0, 0x05000200, 52, 32, 2, 0, 0, 0,
)
load = struct.pack("<8I", 1, 0, base, base, len(binary), len(binary), 5, 4096)
stack = struct.pack("<8I", 0x6474E551, 0, 0, 0, 0, 0, 6, 16)
binary[:len(header + load + stack)] = header + load + stack
output.write_bytes(binary)
