from __future__ import annotations

import argparse
from pathlib import Path

from .pipeline import phonemize_file, phonemize_text

def main():
    p = argparse.ArgumentParser(description="Kyrgyz phonemizer: preprocess + stress + IPA broad phonemes")
    p.add_argument("-i", "--input", type=str, help="input .txt file (utf-8). If omitted, read from stdin.")
    p.add_argument("-o", "--output", type=str, help="output .txt file (utf-8). If omitted, write to stdout.")
    p.add_argument("--keep-punct", action="store_true", help="preserve punctuation")
    p.add_argument("--no-stress", action="store_true", help="disable stress symbol ˈ")
    p.add_argument("--remove-ascii", action="store_true", help="remove ASCII latin/symbol noise (keeps digits & basic punct)")
    args = p.parse_args()

    keep_punct = args.keep_punct
    with_stress = not args.no_stress

    if args.input:
        inp = Path(args.input)
        if args.output:
            outp = Path(args.output)
            phonemize_file(inp, outp, keep_punct=keep_punct, with_stress=with_stress, remove_ascii_symbols=args.remove_ascii)
        else:
            text = inp.read_text(encoding="utf-8")
            print(phonemize_text(text, keep_punct=keep_punct, with_stress=with_stress, remove_ascii_symbols=args.remove_ascii))
    else:
        import sys
        text = sys.stdin.read()
        out = phonemize_text(text, keep_punct=keep_punct, with_stress=with_stress, remove_ascii_symbols=args.remove_ascii)
        if args.output:
            Path(args.output).write_text(out, encoding="utf-8")
        else:
            sys.stdout.write(out)

if __name__ == "__main__":
    main()
