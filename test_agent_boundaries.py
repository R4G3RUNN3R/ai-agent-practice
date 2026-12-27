import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

from call_function import call_function
from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.run_python_file import run_python_file
from functions.write_file import write_file
from functions.repair_guard import allowed_calculator_repair, set_precedence

class Boundaries(unittest.TestCase):
    def test_outside_and_symlinks(self):
        with tempfile.TemporaryDirectory() as d:
            outer = Path(d)
            root = outer/"workspace"
            root.mkdir()
            (outer/"synthetic.txt").write_text("not allowed")
            (root/"external.txt").symlink_to(outer/"synthetic.txt")
            for name in ("../synthetic.txt", "external.txt", "/bin"):
                self.assertTrue(get_file_content(str(root),name).startswith("Error:"))
            self.assertTrue(get_files_info(str(root), "../").startswith("Error:"))
            self.assertTrue(write_file(str(root),"../synthetic.txt","replacement").startswith("Error:"))
            self.assertEqual((outer/"synthetic.txt").read_text(),"not allowed")
    def test_bounded_read(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/"large.txt").write_text("a"*20000)
            self.assertIn("truncated",get_file_content(d,"large.txt"))
            self.assertLess(len(get_file_content(d,"large.txt")),10100)
    def test_unknown_and_owned_root(self):
        for name,args in (("get_files_info",'{"working_directory":"/"}'),("nonexistent","{}")):
            call=NS(id="synthetic",function=NS(name=name,arguments=args))
            self.assertTrue(call_function(call)["content"].startswith("Error:"))
    def test_no_unapproved_python(self):
        self.assertTrue(run_python_file("calculator","pkg/calculator.py").startswith("Error:"))
        self.assertTrue(run_python_file("calculator","main.py",[";anything"]).startswith("Error:"))
    def test_typed_repair_guard(self):
        source='class C:\n def __init__(self):\n  self.precedence={"+":3,"-":1}\n'
        self.assertTrue(allowed_calculator_repair(source,source.replace('"+":3','"+":2')))
        self.assertFalse(allowed_calculator_repair(source,source+"\nimport os"))
        self.assertFalse(allowed_calculator_repair(source,source.replace('"-":1','"-":2')))
    def test_repair_isolated_fixture(self):
        import shutil
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"sample"; shutil.copytree("calculator",root)
            self.assertTrue(set_precedence(str(root),"-",4).startswith("Error:"))
            self.assertIn("Successfully wrote",set_precedence(str(root),"+",3))
            self.assertIn('"result": 20',run_python_file(str(root),"main.py",["3 + 7 * 2"]))
    def test_runner(self):
        self.assertIn('"result": 17',run_python_file("calculator","main.py",["3 + 7 * 2"]))
        self.assertIn("Ran 9 tests",run_python_file("calculator","tests.py"))
if __name__ == "__main__":
    unittest.main()
