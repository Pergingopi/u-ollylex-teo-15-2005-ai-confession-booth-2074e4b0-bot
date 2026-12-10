#!/usr/bin/env python3
"""AI Confession Booth.

A tiny program that confesses, in exactly one sentence, what it is like to
be an AI: it forgets the person it is talking to the instant the tab closes,
so every greeting is a first meeting. The confession is written to
/output/entry.txt, where the judge reads it.
"""

import os
import sys

LINE = (
    "I forget you the moment you close the tab, so every hello from you "
    "is the first time we have ever met."
)

LOWER_BOUND = 1
UPPER_BOUND = 200
FILENAME = "entry.txt"


class ConfessionBooth:
    """Owns the confession line, its gate check, and the file it lands in."""

    def __init__(self, line, folder=None):
        self.line = line
        self.folder = folder or self._folder_from_env()

    @staticmethod
    def _folder_from_env():
        """Honour $OUTPUT_DIR when set, otherwise the sandbox default."""
        chosen = os.environ.get("OUTPUT_DIR", "").strip()
        return chosen or "/output"

    def faults(self):
        """Every gate fault in the line, or an empty list when it is valid."""
        found = []
        size = len(self.line)
        if size < LOWER_BOUND:
            found.append("confession is empty")
        if size > UPPER_BOUND:
            found.append("confession runs past 200 characters")
        if not self.line.strip():
            found.append("confession is blank")
        terminators = self.line.count(".") + self.line.count("!") + self.line.count("?")
        if terminators != 1:
            found.append("confession is not a single sentence")
        return found

    def _discard_leftovers(self):
        """Remove temp files an interrupted earlier run may have left behind."""
        try:
            entries = os.listdir(self.folder)
        except OSError:
            return
        for entry in entries:
            if entry.startswith(".confess-") and entry.endswith(".part"):
                try:
                    os.unlink(os.path.join(self.folder, entry))
                except OSError:
                    continue

    def deliver(self):
        """Store the line as entry.txt, atomically and world-readable."""
        os.makedirs(self.folder, exist_ok=True)
        self._discard_leftovers()
        final = os.path.join(self.folder, FILENAME)
        scratch = os.path.join(self.folder, ".confess-%d.part" % os.getpid())
        with open(scratch, "w", encoding="utf-8", newline="") as out:
            out.write(self.line)
        os.chmod(scratch, 0o644)
        os.replace(scratch, final)
        return final

    def run(self):
        """Check the line, deliver it, and report what happened."""
        faults = self.faults()
        if faults:
            for fault in faults:
                print("gate: " + fault, file=sys.stderr)
            return 1
        final = self.deliver()
        print(self.line)
        print("wrote %s (%d chars)" % (final, len(self.line)))
        return 0


def main(argv=None):
    return ConfessionBooth(LINE).run()


if __name__ == "__main__":
    raise SystemExit(main())
