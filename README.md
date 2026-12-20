# Fastest Run-Length Encoder

[![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/Nghyuu/rle-encoder-entry-1/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/Nghyuu/rle-encoder-entry-1/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Run-length encodes one line of lowercase letters: each maximal run becomes
the letter followed by its decimal length, with no separators
(`aaabbc` becomes `a3b2c1`). The program reads the only file in
`$MAKEFUN_INPUT_DIR` (fallback `/input`) and writes the encoding to the
matching `.out` file in `$MAKEFUN_OUTPUT_DIR` (fallback `/output`).

Instead of looping over runs in Python, it treats the whole input as one
big integer: an XOR with itself shifted by one byte marks every run
boundary, shifted AND-planes measure how far each run extends, and the
letters and count digits are interleaved into a bytearray whose zero
slots are deleted in one C-level translate. Long runs are patched in
afterwards.

Run it with:

```sh
python3 -P -s main.py
```
