#!/usr/bin/env python3
"""
asm2opc.py -- x86_64 assembler/disassembler
by: Christian Lilja

Features:
 - Interactive REPL: assemble (asm <code>) and disassemble (hex <bytes>)
 - Assemble file -> show hex or write raw binary
 - Disassemble binary file -> show assembly
 - Disassemble hex-text file (space/newlines/0x tolerant) -> show assembly

Dependencies:
  pip install keystone-engine capstone
"""
import argparse
import sys
import os
import re
from keystone import Ks, KS_ARCH_X86, KS_MODE_64
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

KS = Ks(KS_ARCH_X86, KS_MODE_64)
CS = Cs(CS_ARCH_X86, CS_MODE_64)

def assemble_x86_64(assembly_code: str) -> bytes | None:
    try:
        encoding, _ = KS.asm(assembly_code)
        return bytes(encoding)
    except Exception as e:
        print(f"[Assemble Error] {e}", file=sys.stderr)
        return None

def disassemble_x86_64(byte_data: bytes, start_addr: int = 0x1000) -> str:
    out = []
    try:
        for insn in CS.disasm(byte_data, start_addr):
            ops = f" {insn.op_str}" if insn.op_str else ""
            out.append(f"{insn.mnemonic}{ops}")
    except Exception as e:
        return f"[Disassemble Error] {e}"
    return "\n".join(out) if out else "(no instructions decoded)"

HEX_CLEAN_RE = re.compile(r"[^0-9A-Fa-f]")

def hex_text_to_bytes(text: str) -> bytes | None:
    # Remove non-hex characters (spaces, commas, newlines, 0x prefixes)
    # Also allow lines like '48 C7 C0' or '0x48,0xC7,...'
    cleaned = HEX_CLEAN_RE.sub("", text)
    if len(cleaned) % 2 != 0:
        print("[Error] Hex input has odd length after cleaning.", file=sys.stderr)
        return None
    try:
        return bytes.fromhex(cleaned)
    except ValueError as e:
        print(f"[Error] Invalid hex data: {e}", file=sys.stderr)
        return None

def repl():
    print("=== x86_64 Assembly/Opcode Tool (interactive) ===")
    print("Commands:")
    print("  asm <code>        -> assemble")
    print("  hex <bytes>       -> disassemble (space or no-space; 0x allowed)")
    print("  exit / quit       -> leave")
    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            continue
        if line.lower() in ("exit", "quit"):
            break
        if line.startswith("asm "):
            code = line[4:].strip()
            bin_data = assemble_x86_64(code)
            if bin_data is not None:
                print("Opcodes:", " ".join(f"{b:02X}" for b in bin_data))
        elif line.startswith("hex "):
            hex_str = line[4:].strip()
            b = hex_text_to_bytes(hex_str)
            if b is not None:
                print("Assembly:\n" + disassemble_x86_64(b))
        else:
            print("[Error] Unknown command. Use 'asm <code>' or 'hex <bytes>'")

def assemble_file(in_path: str, out_bin: str | None):
    if not os.path.exists(in_path):
        print(f"[Error] File '{in_path}' not found.", file=sys.stderr)
        return
    with open(in_path, "r", encoding="utf-8") as f:
        src = f.read()
    bin_data = assemble_x86_64(src)
    if bin_data is None:
        return
    print("Opcodes:", " ".join(f"{b:02X}" for b in bin_data))
    if out_bin:
        with open(out_bin, "wb") as o:
            o.write(bin_data)
        print(f"Binary saved to {out_bin}")

def disasm_bin_file(bin_path: str):
    if not os.path.exists(bin_path):
        print(f"[Error] File '{bin_path}' not found.", file=sys.stderr)
        return
    with open(bin_path, "rb") as f:
        data = f.read()
    print("Assembly:\n" + disassemble_x86_64(data))

def disasm_hex_text_file(hex_path: str):
    if not os.path.exists(hex_path):
        print(f"[Error] File '{hex_path}' not found.", file=sys.stderr)
        return
    with open(hex_path, "r", encoding="utf-8") as f:
        txt = f.read()
    b = hex_text_to_bytes(txt)
    if b is None:
        return
    print("Assembly:\n" + disassemble_x86_64(b))

def main(argv=None):
    parser = argparse.ArgumentParser(description="x86_64 assembler/disassembler")
    parser.add_argument("--repl", action="store_true", help="Interactive REPL (default if no args)")
    parser.add_argument("input", nargs="?", help="Input file (assembly source or binary/hex text depending on flags)")
    parser.add_argument("output", nargs="?", help="Output binary path when assembling")
    parser.add_argument("--disasm-bin", action="store_true", help="Treat input as raw binary and disassemble")
    parser.add_argument("--disasm-hex", action="store_true", help="Treat input as hex-text file and disassemble")
    args = parser.parse_args(argv)

    # If explicitly asked for repl or no args -> repl
    if args.repl or (not args.input and not args.disasm_bin and not args.disasm_hex):
        repl()
        return

    if args.input and args.disasm_bin:
        disasm_bin_file(args.input)
        return

    if args.input and args.disasm_hex:
        disasm_hex_text_file(args.input)
        return

    if args.input:
        # Default: assemble input file
        assemble_file(args.input, args.output)
        return

    parser.print_help()

if __name__ == "__main__":
    main()

