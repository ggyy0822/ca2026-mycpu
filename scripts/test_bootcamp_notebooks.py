# SPDX-License-Identifier: MIT
"""Tests of scripts/bootcamp-notebooks.py."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bootcamp-notebooks.py")
TYPE_DEMONSTRATION = """class MyClass {
  def myMethod = ???
}
println(new MyClass().getClass)"""


def notebook(*cells):
    return {"cells": [{"cell_type": t, "source": s} for t, s in cells], "nbformat": 4}


class NotebookScanTest(unittest.TestCase):
    def run_tool(self, files):
        with tempfile.TemporaryDirectory() as d:
            for name, nb in files.items():
                with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                    json.dump(nb, f)
            return subprocess.run([sys.executable, TOOL, d], capture_output=True, text=True)

    def test_a_blank_code_cell_is_named(self):
        p = self.run_tool({"2.1_first_module.ipynb": notebook(("code", "val x = 1"), ("code", ["simulate(???) {\n", "}"]))})
        self.assertEqual(p.returncode, 1)
        self.assertIn("2.1_first_module.ipynb: cell 1", p.stdout)

    def test_comments_and_markdown_are_not_blanks(self):
        p = self.run_tool({
            "3.6_types.ipynb": notebook(("code", "val y = 2 // was ???"), ("markdown", "the solution replaces ???")),
            "5.9_debug_and_verify.ipynb": notebook(("code", "def program: String = \"nop\"")),
        })
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("2 notebooks, no blank cell", p.stdout)

    def test_examples_are_not_blanks(self):
        p = self.run_tool({
            "2.7_enums_and_bundles.ipynb": notebook(("code", 'val ADDI = BitPat("b?????????????????000?????0010011")')),
            "3.6_types.ipynb": notebook(("code", ["class C {\n", "  def myMethod = ???\n", "}"])),
        })
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_a_bare_blank_beside_a_string_is_named(self):
        p = self.run_tool({"2.7_enums_and_bundles.ipynb": notebook(("code", 'val a = BitPat("b??")\nval b = ???'))})
        self.assertEqual(p.returncode, 1)

    def test_narrow_exemptions(self):
        for src in ("def f: Int = ??? // your code", "def f = ??? // your code", "def answer = ???", 's"""a\nb"""\n// c """\nval x = ???', 'val a = """x"y"""; val b = ???', "val x = ???", "def f(x: Int) = ???"):
            p = self.run_tool({"3.6_types.ipynb": notebook(("code", src))})
            self.assertEqual(p.returncode, 1, src)
            self.assertIn("3.6_types.ipynb: cell 0", p.stdout)

    def test_multiline_string_is_not_a_blank(self):
        p = self.run_tool({"3.6_types.ipynb": notebook(("code", 'val s = """\n???\n"""'))})
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_modules_0_and_1_are_not_read(self):
        p = self.run_tool({"1_intro_to_scala.ipynb": notebook(("code", "???")), "2.1_first_module.ipynb": notebook(("code", "1"))})
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_string_literals_and_block_comments_are_not_blanks(self):
        sources = [
            'val ADDI = BitPat("b?????????????????000?????0010011")',
            r'val text = "escaped quote: \" ???"',
            'val text = """first line\n???\nlast line"""',
            '/* ??? */ val x = 1',
        ]
        for source in sources:
            with self.subTest(source=source):
                p = self.run_tool({"2.7_enums_and_bundles.ipynb": notebook(("code", source))})
                self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_blanks_after_literals_and_inside_interpolations_are_found(self):
        sources = [
            'val pattern = BitPat("b???"); val answer = ???',
            'val url = "https://example.com"; val answer = ???',
            'val text = """???"""; val answer = ???',
            '/* ??? */ val answer = ???',
            'val text = s"answer: ${???}"',
            'val text = s"""answer: ${???}"""',
            'val text = s"${val label = "answer"; ???}"',
            "val quote = '\"'; val answer = ???; val text = \"done\"",
        ]
        for source in sources:
            with self.subTest(source=source):
                p = self.run_tool({"2.7_enums_and_bundles.ipynb": notebook(("code", source))})
                self.assertEqual(p.returncode, 1, p.stdout + p.stderr)

    def test_original_type_demonstration_is_exempt(self):
        p = self.run_tool({"3.6_types.ipynb": notebook(("code", TYPE_DEMONSTRATION))})
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_type_demonstration_exemption_is_narrow(self):
        cases = [
            {"3.6_types.ipynb": notebook(("code", TYPE_DEMONSTRATION), ("code", "val answer = ???"))},
            {"3.6_types.ipynb": notebook(("code", TYPE_DEMONSTRATION + "\nnew MyClass().myMethod"))},
            {"3.6_types.ipynb": notebook(("code", TYPE_DEMONSTRATION + "\nval answer = ???"))},
            {"3.5_other.ipynb": notebook(("code", TYPE_DEMONSTRATION))},
        ]
        for files in cases:
            with self.subTest(files=files):
                p = self.run_tool(files)
                self.assertEqual(p.returncode, 1, p.stdout + p.stderr)

    def test_no_notebook_is_an_error(self):
        self.assertEqual(self.run_tool({}).returncode, 3)


if __name__ == "__main__":
    unittest.main()
