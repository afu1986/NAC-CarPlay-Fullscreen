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
        prior_rules = main.projection.previous_carplay_startup_restore_targets(targets)
        previous = main.projection.previous_sidebar_restore_targets(prior_rules)
        self.assertEqual(
            sha256(main.profile_manifest(previous)).hexdigest(),
            "beb12f13bc161903c78c604dfe167120e55ee1e467b70e1dafba89ba471280d5",
        )

    def test_sidebar_update_accepts_and_restores_earlier_recipes(self):
        previous_manifests = {
            main.projection.PREVIOUS_SIDEBAR_RULES: {
                "centered": "52b204956b617c9b160744f3529452d1f6dbe387e7c6a68d2c38f7d5a9396923",
                "right-margin": "91cbcef9319fd497c0575c619969f2a73eb9952a3d3cf6e563836cfe99924298",
            },
            main.projection.V0314_SIDEBAR_RULES: {
                "centered": "97a540272fa40415771cc3ad34379c6997d5255e4c8cc8c014726e72cdd7aa2a",
                "right-margin": "96e72d3fbe247219dfe0a401c8a7d81e7841b398914f43778bb4a5491827a926",
            },
            main.projection.V0315_SIDEBAR_RULES: {
                "centered": "93babacb584d7482e77d5b45d2a60f324e4565d6a9b671041f2098293de429ed",
                "right-margin": "b30629d3f5cfd54099749ff2e84db8f2f9b6d70a478fefc5bf8f9d2913788337",
            },
        }
        for digest, layouts in previous_manifests.items():
            for layout, expected_manifest in layouts.items():
                with self.subTest(digest=digest, layout=layout):
                    targets = main.projection.load_targets(main.FIRMWARE, layout=layout)
                    previous = main.projection.previous_carplay_startup_restore_targets(targets, digest)
                    self.assertEqual(sha256(main.profile_manifest(previous)).hexdigest(), expected_manifest)
                    updates = [(old, new) for old, new in zip(previous, targets) if old != new]
                    self.assertEqual({new.path for _, new in updates},
                                     {main.projection.SIDEBAR_RULES, main.projection.SIDEBAR_STREAM})
                    for old, new in updates:
                        self.assertIn(old.after, new.allowed)
                        self.assertEqual(sha256(old.materialize(None)).hexdigest(), old.after)
                        self.assertEqual(sha256(new.materialize(None)).hexdigest(), new.after)
                        state = SimpleNamespace(run=lambda _: f"{new.path} {new.after}\n".encode())
                        self.assertEqual(main.restore_file_state(state, [new], {new.path: old.after}),
                                         {new.path: new.after})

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
