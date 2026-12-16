# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

"""
Unit tests for Topgrade resolver and argument builder.
"""

import os
import unittest
from unittest.mock import patch, MagicMock

from src.updater import (
    resolve_topgrade_binary,
    build_topgrade_arguments,
    record_run_history,
    is_recent_successful_run
)


class TestUpdaterModule(unittest.TestCase):
    def test_build_topgrade_arguments_standard(self):
        args = build_topgrade_arguments(dry_run=False)
        self.assertIn("--yes", args)
        self.assertIn("--no-ask-retry", args)
        self.assertIn("--cleanup", args)
        self.assertIn("--disable", args)
        self.assertIn("system", args)
        self.assertNotIn("--dry-run", args)

    def test_build_topgrade_arguments_dry_run(self):
        args = build_topgrade_arguments(dry_run=True)
        self.assertIn("--dry-run", args)
        self.assertIn("--yes", args)

    def test_resolve_topgrade_binary_finds_path(self):
        # We know topgrade exists on this system or can be found in PATH
        binary = resolve_topgrade_binary()
        self.assertTrue(os.path.isfile(binary))
        self.assertTrue(os.access(binary, os.X_OK))

    def test_record_run_history(self):
        sample_run = {
            "timestamp": "2026-10-28T20:00:00Z",
            "durationSeconds": 12.5,
            "exitCode": 0,
            "status": "SUCCESS",
            "dryRun": True
        }
        # Should not raise exception
        record_run_history(sample_run)

    def test_is_recent_successful_run(self):
        # Should execute safely and return a boolean
        result = is_recent_successful_run(cooldown_seconds=10)
        self.assertIsInstance(result, bool)

    @patch("src.updater.record_event")
    @patch("src.updater.record_run_history")
    @patch("src.updater.resolve_topgrade_binary", return_value="/opt/homebrew/bin/topgrade")
    def test_run_system_maintenance_pty_auto_confirms(self, _mock_bin, _mock_hist, _mock_ev):
        from src.updater import run_system_maintenance

        with patch("src.updater.subprocess.Popen") as mock_popen, \
             patch("src.updater.pty.openpty", return_value=(10, 11)), \
             patch("src.updater.os.close"), \
             patch("src.updater.select.select", side_effect=[([10], [], []), ([10], [], [])]), \
             patch("src.updater.os.read", side_effect=[b"Continue? (Y)es/(N)o", b""]), \
             patch("src.updater.os.write") as mock_write:
            proc = MagicMock()
            proc.poll.return_value = 0
            proc.wait.return_value = 0
            mock_popen.return_value = proc

            code = run_system_maintenance(dry_run=True, notify=False, force=True)
            self.assertEqual(code, 0)
            mock_write.assert_called_once_with(10, b"y\n")


if __name__ == "__main__":
    unittest.main()
