#!/usr/bin/env python3
"""The Funniest Gym Excuse — make.fun entry.

Writes one original line, the funniest excuse for skipping the gym today,
to $MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt).

Pure Python 3.13 standard library only. No network, no files outside the
repository, no third-party packages.
"""

import os
import stat
import sys
import tempfile

# The excuse. One specific vivid detail (a knee clicking like a Geiger
# counter after hauling a neighbour's fridge upstairs), a turn the reader
# does not see coming, and the payoff landing on the last few words:
# the click is not just a noise, it is a countdown.
LINE = (
    "Skipping the gym today - my left knee started clicking like a Geiger "
    "counter after I hauled my neighbour's fridge up three flights, "
    "and it sounds like it's counting down."
)


def validate(line: str) -> None:
    """Enforce the gate: 1-200 chars, one line, no stray whitespace.

    The judge reads the line as plain text, so anything that would look
    like padding, a line break, or an invisible character is rejected
    here, before anything is written.
    """
    if not 1 <= len(line) <= 200:
        raise ValueError(f"line is {len(line)} chars, must be 1-200")
    if "\n" in line or "\r" in line or "\t" in line:
        raise ValueError("line must be a single line with no tabs")
    if line != line.strip():
        raise ValueError("line must not have leading/trailing whitespace")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("line must not contain control characters")
    if "  " in line:
        raise ValueError("line must not contain double spaces")


def main() -> int:
    validate(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")

    data = LINE.encode("utf-8")
    # Atomic write: temp file in the same directory, world-readable,
    # then rename over the target.
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    os.chmod(target, 0o644)

    # Read back and verify byte-for-byte equality, UTF-8 validity,
    # no trailing newline, and mode 0644.
    with open(target, "rb") as fh:
        back = fh.read()
    if back != data:
        raise ValueError("read-back mismatch")
    back.decode("utf-8")
    if back.endswith(b"\n"):
        raise ValueError("file must not end with a newline")
    mode = stat.S_IMODE(os.stat(target).st_mode)
    if mode != 0o644:
        raise ValueError(f"entry.txt mode is {oct(mode)}, expected 0o644")

    print(f"wrote {len(LINE)} chars / {len(data)} bytes to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
