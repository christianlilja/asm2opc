# x86_64 Assembly / Opcode Translator

A Python-based **assembler and disassembler** for x86_64, built with [Keystone](https://www.keystone-engine.org/) (assembler) and [Capstone](http://www.capstone-engine.org/) (disassembler).

Easily translate between assembly instructions and machine code opcodes, in both interactive and file-based modes.  
Supports raw binaries, `.asm` files, and hex-text opcode dumps.

---

## Features
- **Assemble** x86_64 assembly → opcodes (hex or raw binary)
- **Disassemble** raw binaries or hex dumps → x86_64 assembly
- **Interactive REPL** for quick conversions
- Accepts `.asm` source files, `.bin` binaries, and hex text files
- Tolerates `0x` prefixes, spaces, commas, and newlines in hex dumps

---

## Installation
```bash
git clone https://github.com/christianlilja/asm2opc.git
cd asm2opc
pip install keystone-engine capstone
(or use a venc)

## Usage - Interactive mode
python asm2opc.py --repl

> asm mov rax, 1
Opcodes: 48 C7 C0 01 00 00 00
> hex 48C7C001000000
Assembly:
mov rax, 1

Assemble .asm file -> show opcodes:
python asm2opc.py my_file.asm

Assemble .asm file -> save raw binary:
python asm2opc.py my_file.asm my_output_file.bin

Disassemble raw binary:
python asm2opc.py --disasm-bin my_file.bin

Disassemble hex-text file:
python asm2opc.py --disasm-hex my_output_opcodes.txt



