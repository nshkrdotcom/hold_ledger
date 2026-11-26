"""Offline consistency checks for the Lynx Hex release pin."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class LynxSourcePinTest(unittest.TestCase):
    def test_hex_spec_lock_and_policy_pin_match(self) -> None:
        mix = (ROOT / "mix.exs").read_text(encoding="utf-8")
        lock = (ROOT / "mix.lock").read_text(encoding="utf-8")
        pins = (ROOT / "scripts/verify_pins.py").read_text(encoding="utf-8")

        versions = re.findall(r'\{:lynx, "([0-9.]+)", only: :test\}', mix)
        self.assertEqual(len(versions), 1, "exactly one Lynx Hex version expected")
        locks = re.findall(
            r'^  "lynx": \{:hex, :lynx, "([0-9.]+)", .*"hexpm", "([0-9a-f]{64})"\},$',
            lock,
            flags=re.M,
        )
        self.assertEqual(len(locks), 1, "exactly one Lynx Hex lock expected")
        version, checksum = locks[0]
        self.assertEqual(versions, [version])
        self.assertIn(f'LYNX_VERSION = "{version}"', pins)
        self.assertIn(f'LYNX_CHECKSUM = "{checksum}"', pins)
        guide = (ROOT / "guides/verification.md").read_text(encoding="utf-8")
        self.assertIn(f"This checkout pins Lynx `{version}` from Hex", guide)
        self.assertIn(f"/lynx/{version}/files/README.md", guide)


if __name__ == "__main__":
    unittest.main()
