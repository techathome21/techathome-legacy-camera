import importlib.util
import pathlib
import unittest

path = pathlib.Path(__file__).parents[1] / "custom_components/techathome_legacy_camera/protocol.py"
spec = importlib.util.spec_from_file_location("netwave_protocol", path)
protocol = importlib.util.module_from_spec(spec)
spec.loader.exec_module(protocol)

class TestProtocol(unittest.TestCase):
    def test_motion(self):
        value = protocol.parse_status("var id='SYNTHETIC';\nvar alarm_status=1;\nvar sys_ver='17.37.2.41';")
        self.assertEqual(value["alarm_status"], 1)
        self.assertEqual(value["sys_ver"], "17.37.2.41")
    def test_idle(self):
        self.assertEqual(protocol.parse_status("var id='TEST';\nvar alarm_status=0;")["alarm_status"], 0)
    def test_invalid(self):
        for body in ("unauthorized", "var alarm_status=1;", "var id='TEST';"):
            with self.assertRaises(ValueError):
                protocol.parse_status(body)
    def test_picture(self):
        self.assertEqual(protocol.parse_picture("var resolution=8;\nvar brightness=120;\nvar contrast=5;\nvar flip=1;")["brightness"], 120)
    def test_no_execution(self):
        self.assertEqual(protocol.parse_vars("alert('ignored');\nvar alias='';"), {"alias": ""})
