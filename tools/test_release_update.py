import io
import json
import unittest
from unittest.mock import patch
from urllib.error import URLError

import release_update as updater


class ReleaseUpdateTest(unittest.TestCase):
    def check_release(self, **overrides):
        release = {
            "tag_name": "v0.1.10",
            "draft": False,
            "prerelease": False,
            "assets": [{"name": updater.WINDOWS_ASSET_NAME, "state": "uploaded"}],
        }
        release.update(overrides)
        with patch.object(updater, "urlopen", return_value=io.StringIO(json.dumps(release))):
            return updater.check_for_update("v0.1.2")

    def test_newer_version_links_to_the_official_exe(self):
        update = self.check_release(assets=[{
            "name": updater.WINDOWS_ASSET_NAME,
            "state": "uploaded",
            "browser_download_url": "https://example.com/unrelated.exe",
        }])
        self.assertEqual(update.version, "v0.1.10")
        self.assertEqual(
            update.download_url,
            "https://github.com/OwenSalah-sk/lapd-report-filler/releases/download/"
            "v0.1.10/LAPD-Report-Filler-windows-x64.exe",
        )

    def test_current_older_and_prerelease_versions_are_ignored(self):
        for tag in ("v0.1.2", "v0.1.1", "v0.1.10-rc.1"):
            with self.subTest(tag=tag):
                self.assertIsNone(self.check_release(tag_name=tag))
        self.assertIsNone(self.check_release(prerelease=True))
        self.assertIsNone(self.check_release(draft=True))

    def test_update_requires_an_uploaded_windows_exe(self):
        self.assertIsNone(self.check_release(assets=[]))
        self.assertIsNone(self.check_release(assets=[{
            "name": updater.WINDOWS_ASSET_NAME, "state": "starter",
        }]))
        self.assertIsNone(self.check_release(assets=[{
            "name": "source.zip", "state": "uploaded",
        }]))

    def test_offline_and_invalid_responses_report_check_failure(self):
        with patch.object(updater, "urlopen", side_effect=URLError("offline")):
            with self.assertRaises(updater.UpdateCheckError):
                updater.check_for_update("v0.1.2")
        with patch.object(updater, "urlopen", return_value=io.StringIO("invalid JSON")):
            with self.assertRaises(updater.UpdateCheckError):
                updater.check_for_update("v0.1.2")
