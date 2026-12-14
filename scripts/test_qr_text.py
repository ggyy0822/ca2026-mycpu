#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Compile the QR_TEXT header that the real software Makefile generates."""

import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class QrTextHeaderTest(unittest.TestCase):
    def test_compiled_text_preserves_the_input_bytes(self):
        texts = [
            "https://github.com/sysprog21/ca2026-mycpu",
            "",
            "AB" * 41 + "C",
            "中文 'quoted' \"text\" \\ backslash",
        ]
        with tempfile.TemporaryDirectory(prefix="mycpu-qr-text-") as scratch:
            build = pathlib.Path(scratch)
            header = build / "sw/mycpu/rv32i/obj/qrcode/qr_text_gen.h"
            executable = build / "read-qr-text"
            for text in texts:
                with self.subTest(text=text):
                    subprocess.run(
                        [
                            "make",
                            "--no-print-directory",
                            "-C",
                            str(ROOT / "software"),
                            str(header),
                            f"BUILD={build}",
                            "PLATFORM=mycpu",
                            "ARCH=rv32i",
                            f"QR_TEXT={text}",
                        ],
                        check=True,
                        capture_output=True,
                    )
                    subprocess.run(
                        ["cc", "-x", "c", "-include", str(header), "-o", str(executable), "-"],
                        input=(
                            b"#include <stdio.h>\n"
                            b"int main(void) {\n"
                            b"  const unsigned char text[] = QR_TEXT;\n"
                            b"  return fwrite(text, 1, sizeof(text) - 1, stdout) != sizeof(text) - 1;\n"
                            b"}\n"
                        ),
                        check=True,
                        capture_output=True,
                    )
                    self.assertEqual(
                        subprocess.check_output([str(executable)]), text.encode("utf-8")
                    )


if __name__ == "__main__":
    unittest.main()
