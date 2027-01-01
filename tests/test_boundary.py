import ast
import sys
import unittest
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent.parent / "violet"


def outside_imports(source):
    names = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and not node.level:
            names.add(node.module)
    return {name for name in names
            if name.split(".")[0] not in sys.stdlib_module_names | {"violet"}}


class BoundaryTests(unittest.TestCase):
    def test_package_imports_only_standard_library(self):
        files = list(PACKAGE.rglob("*.py"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(path.name):
                self.assertEqual(outside_imports(path.read_text("utf-8")), set())

    def test_nested_outside_import_is_found(self):
        source = "import json\nfrom . import x\ndef f():\n    from litellm.main import y\n"
        self.assertEqual(outside_imports(source), {"litellm.main"})
