"""
Hack Assembler  -  Nand to Tetris Capstone
Roll no: 173   K = 73   (K mod 3 = 1)
Extra feature: for a wrong line, print a clear message with the line number
(e.g. "Line 7: invalid instruction") instead of crashing.

Usage:  python assembler.py Prog.asm        -> writes Prog.hack
"""
import sys
import os

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101", "!A": "0110001",
    "-D": "0001111", "-A": "0110011", "D+1": "0011111", "A+1": "0110111",
    "D-1": "0001110", "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011", "M+1": "1110111",
    "M-1": "1110010", "D+M": "1000010", "D-M": "1010011", "M-D": "1000111",
    "D&M": "1000000", "D|M": "1010101",
}
DEST = {"": "000", "M": "001", "D": "010", "MD": "011",
        "A": "100", "AM": "101", "AD": "110", "AMD": "111"}
JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}

PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576,
}
for i in range(16):
    PREDEFINED["R%d" % i] = i


def clean(line):
    """Remove comments and all white space."""
    if "//" in line:
        line = line[:line.index("//")]
    return "".join(line.split())


def valid_symbol(s):
    if not s or s[0].isdigit():
        return False
    return all(c.isalnum() or c in "_.$:" for c in s)


def assemble(lines):
    symbols = dict(PREDEFINED)
    errors = []
    code = []  # (line_number, cleaned text)

    # ---------- First reading: remove comments/blanks, record labels ----------
    for num, raw in enumerate(lines, start=1):
        text = clean(raw)
        if not text:
            continue
        if text.startswith("("):
            if not text.endswith(")") or text.count("(") != 1 or text.count(")") != 1:
                errors.append("Line %d: invalid label '%s'" % (num, text))
                continue
            name = text[1:-1]
            if not valid_symbol(name):
                errors.append("Line %d: invalid label name '%s'" % (num, name))
            elif name in symbols:
                errors.append("Line %d: label '%s' is already defined" % (num, name))
            else:
                symbols[name] = len(code)   # address of the next instruction
            continue
        code.append((num, text))

    # ---------- Second reading: translate to 16 bits ----------
    next_var = 16
    out = []
    for num, text in code:
        if text.startswith("@"):                       # A-instruction
            val = text[1:]
            if val == "":
                errors.append("Line %d: invalid instruction '@' has no value" % num)
                continue
            if val.isdigit():
                n = int(val)
                if n > 32767:
                    errors.append("Line %d: address %d is too large (max 32767)" % (num, n))
                    continue
            elif valid_symbol(val):
                if val not in symbols:
                    symbols[val] = next_var
                    next_var += 1
                n = symbols[val]
            else:
                errors.append("Line %d: invalid instruction '%s'" % (num, text))
                continue
            out.append(format(n, "016b"))
        else:                                          # C-instruction
            dest, comp, jump = "", text, ""
            if "=" in comp:
                dest, comp = comp.split("=", 1)
            if ";" in comp:
                comp, jump = comp.split(";", 1)
            if dest not in DEST:
                errors.append("Line %d: invalid dest '%s' in '%s'" % (num, dest, text))
            elif comp not in COMP:
                errors.append("Line %d: invalid instruction '%s' (bad comp '%s')" % (num, text, comp))
            elif jump not in JUMP:
                errors.append("Line %d: invalid jump '%s' in '%s'" % (num, jump, text))
            else:
                out.append("111" + COMP[comp] + DEST[dest] + JUMP[jump])
    return out, errors


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".asm"):
        print("Usage: python assembler.py Prog.asm")
        sys.exit(1)
    path = sys.argv[1]
    try:
        with open(path) as f:
            lines = f.readlines()
    except OSError as e:
        print("Cannot open file: %s" % e)
        sys.exit(1)

    out, errors = assemble(lines)
    if errors:
        for e in errors:
            print(e)
        print("Assembly failed: %d error(s). No .hack file written." % len(errors))
        sys.exit(1)

    hack = os.path.splitext(path)[0] + ".hack"
    with open(hack, "w") as f:
        f.write("\n".join(out) + "\n")
    print("OK: %s written (%d instructions)" % (hack, len(out)))


if __name__ == "__main__":
    main()
