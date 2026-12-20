import os

FF_TABLE = b"\x00" + b"\xff" * 255
CONT_TABLE = b"\x01" + b"\x00" * 255
BOUND_TABLE = b"\x00" + b"\x01" * 255


def long_run_length(data, start, patterns):
    """Length of the run at start, known to be at least 10."""
    n = len(data)
    letter = data[start]
    pattern = patterns[letter]
    end = start + 10
    step = 128
    while end + step <= n and data[end:end + step] == pattern * (step // 128):
        end += step
        step *= 2
    while step > 1:
        step //= 2
        chunk = pattern * (step // 128) if step >= 128 else bytes((letter,)) * step
        if end + step <= n and data[end:end + step] == chunk:
            end += step
    return end - start


def encode(data):
    n = len(data)
    if n == 0:
        return b""
    # diff[i] = data[i] ^ data[i-1] (diff[0] = data[0]); zero exactly at
    # positions that continue the previous letter's run.
    x = int.from_bytes(data, "little")
    diff = (x ^ (x << 8)).to_bytes(n + 1, "little")[:n]
    # ff has 0xff at run starts, 0 elsewhere; cont has 1 at continuations.
    ff = int.from_bytes(diff.translate(FF_TABLE), "little")
    cont = int.from_bytes(diff.translate(CONT_TABLE), "little")

    # Plane s_j has byte 1 at i exactly when the run through i extends
    # more than j letters past i.  Summing planes gives, per position,
    # how far its run extends, capped where we stop summing: a holds
    # min(extension, 8) and b holds the ones digit for extensions 9..18
    # (run lengths 10..19).  s9 / s19 mark extensions of 9 / 19+.
    shifted = cont >> 8
    plane = shifted
    a = plane
    b = 0
    s9 = 0
    s19 = 0
    if plane:
        for j in range(2, 20):
            shifted >>= 8
            plane &= shifted
            if not plane:
                break
            if j <= 8:
                a += plane
            elif j == 9:
                s9 = plane
                # Few long runs: stop here and patch their counts in
                # afterwards instead of summing the remaining planes.
                if plane.bit_count() <= 1000:
                    s19 = plane
                    break
            elif j <= 18:
                b += plane
            else:
                s19 = plane

    # First count character per position: '1' + a for run lengths 1..9,
    # '1' (the tens digit) for lengths 10..19, and a 0x80 placeholder
    # for longer runs, whose counts are patched in below.
    first = a + int.from_bytes(b"1" * n, "little")
    ones = 0
    if s9:
        first -= s9 << 3
        if s19:
            first += (s19 << 6) + (s19 << 3) + (s19 << 2) + (s19 << 1) + s19
        if s19 is not s9:
            # Ones digit for lengths 10..19, kept only at run starts;
            # it is placed in the following letter slot, which is
            # otherwise zero for a run that long.
            mask9 = (s9 << 7) - s9
            mask19 = (s19 << 7) - s19 if s19 else 0
            ones = (b + int.from_bytes(b"0" * n, "little")) & (mask9 ^ mask19) & ff

    # Interleave letter slots and count slots, zero everywhere except
    # at run starts (and the ones-digit slot), then delete the zeros.
    letters = (x & ff) | (ones << 8)
    counts = first & ff
    out = bytearray(2 * n)
    out[0::2] = letters.to_bytes(n, "little")
    out[1::2] = counts.to_bytes(n, "little")
    compact = bytes(out).translate(None, b"\x00")
    if not s19:
        return compact

    # Patch placeholder counts: locate the long run starts from the
    # s19 plane masked to run starts, measure each run, and join the
    # compacted pieces around the true counts.
    bound = int.from_bytes(diff.translate(BOUND_TABLE), "little")
    long_mask = (s19 & bound).to_bytes(n, "little")
    gaps = long_mask.split(b"\x01")
    patterns = {c: bytes((c,)) * 128 for c in range(97, 123)}
    true_counts = []
    pos = len(gaps[0])
    for gap in gaps[1:]:
        true_counts.append(str(long_run_length(data, pos, patterns)).encode())
        pos += 1 + len(gap)
    pieces = compact.split(b"\x80")
    parts = [None] * (2 * len(pieces) - 1)
    parts[0::2] = pieces
    parts[1::2] = true_counts
    return b"".join(parts)


def main():
    in_dir = os.getenv("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.getenv("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
        if name is None:
            name = entry
    with open(in_dir + "/" + name, "rb") as f:
        data = f.read()
    if data[-1:] == b"\n":
        data = data[:-1]
        if data[-1:] == b"\r":
            data = data[:-1]
    elif data[-1:] == b"\r":
        data = data[:-1]
    result = encode(data)
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    out_path = out_dir + "/" + out_name
    with open(out_path, "wb") as f:
        f.write(result)
        f.write(b"\n")
    os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
