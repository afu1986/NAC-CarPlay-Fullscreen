"""Verify historical backup manifests and restore-state validation."""

from hashlib import sha256
from io import BytesIO
import tarfile
from types import SimpleNamespace
import unittest

import main


class RestoreTests(unittest.TestCase):
    def test_v031_manifest_matches_the_released_profile(self):
        targets = main.projection.load_v031_restore_targets()
        manifest = main.profile_manifest(targets)
        self.assertEqual(
            sha256(manifest).hexdigest(),
            "8f5ab451b17b9d7ce41c2c215999fa43bc6413d8ec74d3b8edcc027e6c232b9d",
        )

    def test_pre_volume_update_manifest_matches_v0310(self):
        targets = main.projection.load_targets(main.FIRMWARE, layout="right-margin")
        previous = main.projection.previous_sidebar_restore_targets(targets)
        self.assertEqual(
            sha256(main.profile_manifest(previous)).hexdigest(),
            "beb12f13bc161903c78c604dfe167120e55ee1e467b70e1dafba89ba471280d5",
        )

    def test_restore_accepts_original_carplay_file_and_uses_it_without_patching(self):
        original = b"stock bytes"
        path = main.projection.CARPLAY_AL
        target = main.projection.Target(path, "preserve", (main.sha(original),), "1" * 64, None, {}, None)
        connection = SimpleNamespace(run=lambda _: f"{path} {target.before}\n".encode())
        state = main.restore_file_state(connection, [target], {path: target.before})
        payload, _ = main.build_payload(
            [target], lambda _: original, full_projection=True, restore_state=state,
        )
        with tarfile.open(fileobj=BytesIO(payload)) as archive:
            self.assertEqual(archive.extractfile("payload/" + path).read(), original)
        with self.assertRaises(main.ProfileError):
            main.build_payload([target], lambda _: b"changed", full_projection=True, restore_state=state)

    def test_restore_rejects_different_known_upgrade_or_unknown_file(self):
        path = main.projection.CARPLAY_AL
        target = next(item for item in main.projection.load_v031_restore_targets() if item.path == path)
        latest = next(item.after for item in main.projection.load_targets(main.FIRMWARE) if item.path == path)
        for digest in (latest, "0" * 64):
            with self.subTest(digest=digest), self.assertRaises(main.ProfileError) as error:
                main.restore_file_state(SimpleNamespace(run=lambda _: f"{path} {digest}\n".encode()),
                                        [target], {path: target.before})
            self.assertEqual(error.exception.path, path)


if __name__ == "__main__":
    unittest.main()
