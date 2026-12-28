import hashlib
import unittest

from scripts.update_cask import update

PIN = '  version "0.4.0-rc.1-qwen.1"\n  sha256 "' + "a" * 64 + '"\n'
NEXT = "0.4.0-rc.1-qwen.2"


def checksum(version, name):
    return ("b" * 64 + "  " + name + "\n").encode()


def fixture(version=NEXT):
    name = f"DeepSeek-Harness-Qwen-{version}-mac-arm64-adhoc.dmg"
    sha = hashlib.sha256(checksum(version, name)).hexdigest()
    return {"tag_name": "v" + version, "draft": False, "assets": [
        {"name": name, "state": "uploaded", "digest": "sha256:" + "b" * 64},
        {"name": name + ".sha256", "state": "uploaded", "digest": "sha256:" + sha},
    ]}


class UpdateTests(unittest.TestCase):
    def test_new_release_then_no_change(self):
        updated = update(PIN, [fixture()], checksum)
        self.assertEqual(updated, PIN.replace("qwen.1", "qwen.2").replace("a" * 64, "b" * 64))
        self.assertEqual(update(updated, [fixture()], checksum), updated)

    def test_ignores_drafts_unrelated_versions_and_incomplete_uploads(self):
        candidates = [fixture(), dict(fixture("0.6.0-qwen.1"), draft=True), fixture("0.7.0"),
                      dict(fixture("0.8.0-qwen.1"), assets=[])]
        self.assertIn(NEXT, update(PIN, candidates, checksum))

    def test_numeric_order_and_stable_versions(self):
        releases = [fixture("0.4.0-rc.2-qwen.9"), fixture("0.4.0-rc.2-qwen.11")]
        self.assertIn("qwen.11", update(PIN, releases, checksum))
        self.assertIn("0.4.0-qwen.1", update(PIN, releases + [fixture("0.4.0-qwen.1")], checksum))

    def test_fails_closed_on_replacement_downgrade_and_mismatches(self):
        for version in ("0.4.0-rc.1-qwen.1", "0.3.0-qwen.5"):
            with self.assertRaises(ValueError):
                update(PIN, [fixture(version)], checksum)
        for index in (0, 1):
            release = fixture()
            release["assets"][index]["digest"] = "sha256:" + "c" * 64
            with self.assertRaises(ValueError):
                update(PIN, [release], checksum)
