import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from prolog_bridge import parse_preferences, query_prolog, PrologError


class BridgeTests(unittest.TestCase):
    def test_usage_and_portability_mapping(self):
        for display, atom in (("Studying","entry_level"),("Office Work","office"),
                ("Programming","programming"),("Graphic Design","design"),("Gaming","gaming")):
            self.assertEqual(parse_preferences(display,"150000","Yes"), (atom,150000,"yes"))
            self.assertEqual(parse_preferences(display,"300000","No"), (atom,300000,"no"))

    def test_invalid_inputs(self):
        for args in (("Select usage","200000","Yes"),("Gaming","0","Yes"),
                     ("Gaming","-1","Yes"),("Gaming","1.5","No"),("Gaming","200,000","No"),
                     ("Gaming","200000","Medium"),("Gaming","x),halt","No")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                parse_preferences(*args)

    def mock_engine(self, response):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            for name in ("advisor.pl","specification.pl"):
                (base/name).touch()
            proc=subprocess.CompletedProcess([],0,json.dumps(response),"")
            with patch("prolog_bridge.BASE",base), patch("prolog_bridge.shutil.which",return_value="swipl"), patch("prolog_bridge.subprocess.run",return_value=proc) as run:
                result=query_prolog("Programming","200000","No")
                self.assertIn("advise_json(programming,200000,no)",run.call_args.args[0])
                self.assertEqual(result,response)
                self.assertEqual(run.call_args.kwargs["timeout"],12)

    def test_success(self):
        self.mock_engine(dict(status="ok",**{"class":"balanced"},cpu="Mid-range CPU",ram="16 GB",storage="512 GB SSD",gpu="Integrated graphics for general use",rule="r12"))

    def test_warning(self):
        self.mock_engine(dict(status="warning",reason="budget_too_low",rule="r11"))

    def test_invalid_status(self):
        self.mock_engine(dict(status="invalid_input"))

    def test_missing_executable(self):
        with patch("prolog_bridge.shutil.which",return_value=None), self.assertRaises(PrologError):
            query_prolog("Programming","200000","No")

    def test_missing_prolog_files(self):
        with tempfile.TemporaryDirectory() as tmp, patch("prolog_bridge.BASE",Path(tmp)), patch("prolog_bridge.shutil.which",return_value="swipl"), self.assertRaises(PrologError):
            query_prolog("Programming","200000","No")


if __name__ == "__main__":
    unittest.main()
