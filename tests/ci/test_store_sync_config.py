import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[2] / '.github/scripts/check_store_sync_config.py'


class StoreSyncConfigTest(unittest.TestCase):
    def check(self, event, product, expected_code, enabled):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'output'
            summary = Path(tmp) / 'summary'
            env = dict(os.environ, GITHUB_EVENT_NAME=event, MSSTORE_PRODUCT_ID=product,
                       GITHUB_OUTPUT=str(output), GITHUB_STEP_SUMMARY=str(summary))
            result = subprocess.run([sys.executable, str(SCRIPT)], env=env,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, expected_code, result.stderr)
            self.assertEqual(output.read_text(), f'enabled={enabled}\n')
            if product.strip():
                self.assertNotIn(product, result.stdout + result.stderr)
                self.assertFalse(summary.exists())
            else:
                self.assertIn('not configured', summary.read_text())
                self.assertIn('::notice::' if event == 'schedule' else '::error::', result.stdout)

    def test_schedule_without_product_is_explicit_noop(self):
        self.check('schedule', '', 0, 'false')

    def test_whitespace_product_is_unconfigured(self):
        self.check('schedule', '  ', 0, 'false')

    def test_manual_without_product_fails(self):
        self.check('workflow_dispatch', '', 1, 'false')

    def test_configured_schedule_proceeds(self):
        self.check('schedule', '9TESTPRODUCT', 0, 'true')

    def test_configured_manual_proceeds(self):
        self.check('workflow_dispatch', '9TESTPRODUCT', 0, 'true')


if __name__ == '__main__':
    unittest.main()
