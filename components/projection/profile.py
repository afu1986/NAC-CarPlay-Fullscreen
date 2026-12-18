"""Public projection recipes reconstructed from verified files on the NAC."""
from __future__ import annotations

from dataclasses import dataclass, replace
import json
from pathlib import Path, PurePosixPath
import re

from components.carplay_fullscreen.profile import FIRMWARE, ProfileError, sha

DIRECTORY = Path(__file__).resolve().parent
FIRMWARES = ("42.03.31.32", "44.06.44.22", "44.07.05.22", "44.07.33.32")
RIGHT_MARGIN_FIRMWARES = ("44.06.44.22", "44.07.05.22", "44.07.33.32")
RIGHT_MARGIN_PATHS = {
    "usr/share/ovip/CarPlayHMILib/libCarPlayHMILib.so.1.0.0",
    "opt/nac-carplay-fullscreen/foreground.sh",
}
AUTO_SERVICE = "nac-aa-auto-open.service"
CARPLAY_AL = "usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0"
SIDEBAR_RULES = "opt/nac-carplay-fullscreen/sidebar-state.awk"
PREVIOUS_SIDEBAR_RULES = "af64e16565357a46999ff28a4d3fd021a1864db964cc611c784cec8a174989df"
V0314_SIDEBAR_RULES = "f185f72481819733a3a055f8427395d6586c18b71119cea900bc671ec11e197c"
SIDEBAR_STREAM = "opt/nac-carplay-fullscreen/foreground-stream.sh"
V0315_SIDEBAR_STREAM = "031b83187e11490546f518ded3bf5082c747133ca9d4b828e9c5badd3b09b959"
V0315_SIDEBAR_RULES = "0b070f397af3f8e8d24d8a035d55773a68d82bb3909acab0d5d58a20f652478a"
SIDEBAR_HMI = "usr/lib/ovip/HMIInternal/HMIInternalApplication/libHMIInternalApplication.so.1.0.0"
HASH = re.compile(r"[a-f0-9]{64}")


def decode_edits(rows, encoding):
    edits = []
    end = 0
    for start, stop, replacement in rows:
        if type(start) is not int or type(stop) is not int or not end <= start <= stop:
            raise ValueError("Invalid projection patch offsets")
        data = bytes.fromhex(replacement) if encoding == "hex" else replacement.encode("utf-8")
        edits.append((start, stop, data))
        end = stop
    return tuple(edits)


def apply_edits(data, edits, expected, path):
    cursor = 0
    parts = []
    for start, stop, replacement in edits:
        if stop > len(data):
            raise ProfileError("Patch output failed SHA-256 verification at {path}.", path)
        parts.extend((data[cursor:start], replacement))
        cursor = stop
    parts.append(data[cursor:])
    output = b"".join(parts)
    if sha(output) != expected:
        raise ProfileError("Patch output failed SHA-256 verification at {path}.", path)
    return output


@dataclass(frozen=True)
class Target:
    path: str
    permissions: str
    allowed: tuple[str, ...]
    after: str
    helper: bytes | None
    variants: dict
    stock_edits: tuple | None

    @property
    def before(self):
        return self.allowed[0]

    def materialize(self, read):
        if self.helper is not None:
            return self.helper
        data = read(self.path)
        actual = sha(data)
        if actual == self.after:
            return data
        if actual not in self.variants:
            raise ProfileError("Unexpected firmware file at {path}.", self.path)
        return apply_edits(data, self.variants[actual], self.after, self.path)

    def stock(self, data):
        if self.stock_edits is None:
            return None
        return apply_edits(data, self.stock_edits, self.before, self.path)


def load_targets(firmware, *, layout=None, previous_carplay_size=False):
    if firmware not in FIRMWARES or layout not in (None, "centered", "right-margin"):
        raise ValueError("Unknown projection profile")
    if layout == "right-margin" and firmware not in RIGHT_MARGIN_FIRMWARES:
        raise ValueError("Unknown right-margin profile")
    if previous_carplay_size and firmware != FIRMWARE:
        raise ValueError("Unknown previous CarPlay size profile")
    rows = json.loads((DIRECTORY / f"{firmware}.json").read_text(encoding="utf-8"))
    layout_paths = {row["path"] for row in rows if "layouts" in row}
    if layout_paths != (RIGHT_MARGIN_PATHS if firmware in RIGHT_MARGIN_FIRMWARES else set()):
        raise ValueError("Invalid projection layout targets")
    targets = []
    for row in rows:
        if previous_carplay_size and row["path"] == CARPLAY_AL:
            row = {**row, **row["previous"]}
        if layout is not None and "layouts" in row:
            choice = row["layouts"][layout]
            if set(choice) - {"before", "after", "helper", "patches"}:
                raise ValueError("Invalid projection layout changes")
            if "patches" in choice:
                choice = {**choice, "patches": {**row["patches"], **choice["patches"]}}
            row = {**row, **choice}
        path, mode, after = (row[key] for key in ("path", "permissions", "after"))
        allowed = tuple(row["before"])
        relative = PurePosixPath(path)
        if (
            not re.fullmatch(r"[a-zA-Z0-9_./@-]+", path) or relative.is_absolute()
            or relative.as_posix() != path or len(relative.parts) < 2 or ".." in relative.parts
            or relative.parts[0] not in {"usr", "etc", "opt", "media"}
            or not HASH.fullmatch(after) or mode not in {"preserve", "644", "755"}
            or not allowed or len(set(allowed)) != len(allowed)
            or any(value != "absent" and not HASH.fullmatch(value) for value in allowed)
        ):
            raise ValueError("Invalid projection target")
        helper = None
        variants = {}
        stock_edits = None
        if "helper" in row:
            helpers = {relative.name, *(f"{version}/{relative.name}" for version in FIRMWARES)}
            if layout == "right-margin" and path in RIGHT_MARGIN_PATHS:
                helpers.add(f"right-margin/{relative.name}")
            if row["helper"] not in helpers:
                raise ValueError("Invalid projection helper path")
            if "absent" not in allowed or mode == "preserve":
                raise ValueError("Invalid helper compatibility")
            helper = (DIRECTORY / "helpers" / row["helper"]).read_bytes()
            if sha(helper) != after:
                raise ProfileError("Bundled helper failed SHA-256 verification at {path}.", path)
        else:
            encoding = row["encoding"]
            if (
                encoding not in {"hex", "utf-8"} or "absent" in allowed
                or mode != "preserve" or set(row["patches"]) != set(allowed)
            ):
                raise ValueError("Invalid projection patch variants")
            variants = {digest: decode_edits(edits, encoding) for digest, edits in row["patches"].items()}
            if "stock_edits" in row:
                stock_edits = decode_edits(row["stock_edits"], encoding)
        targets.append(Target(path, mode, allowed, after, helper, variants, stock_edits))
    if len(targets) != 40 or len({target.path for target in targets}) != 40:
        raise ValueError("Invalid projection target set")
    if sum(target.stock_edits is not None for target in targets) != 2:
        raise ValueError("Invalid shared system information targets")
    return targets


def previous_carplay_startup_restore_targets(targets, digest=PREVIOUS_SIDEBAR_RULES):
    """Match 44.07.33.32 backups created before the log rotation update."""
    rule_source = {
        PREVIOUS_SIDEBAR_RULES: "sidebar-state.awk",
        V0314_SIDEBAR_RULES: "legacy-0.3.14/sidebar-state.awk",
        V0315_SIDEBAR_RULES: "legacy-0.3.15/sidebar-state.awk",
    }[digest]
    previous = {
        SIDEBAR_RULES: (digest, rule_source),
        SIDEBAR_STREAM: (V0315_SIDEBAR_STREAM, "foreground-stream.sh"),
    }
    restored = []
    for target in targets:
        if target.path in previous:
            expected, source = previous[target.path]
            if expected in target.allowed:
                data = (DIRECTORY / "helpers" / source).read_bytes()
                if sha(data) != expected:
                    raise ProfileError("Bundled helper failed SHA-256 verification at {path}.", target.path)
                target = replace(target, after=expected, allowed=target.allowed[:target.allowed.index(expected)],
                                 helper=data)
        restored.append(target)
    return restored


def previous_sidebar_restore_targets(targets):
    """Match backups taken before the volume-popup sidebar update."""
    return [replace(target, after=target.allowed[-1], allowed=target.allowed[:-1])
            if target.path == SIDEBAR_HMI else target for target in targets]


def load_v031_restore_targets():
    """Match the 37-target 0.3.1 backup. Restore uses verified live bytes for rollback."""
    current = {target.path: target for target in load_targets(FIRMWARE)}
    targets = []
    for row in (DIRECTORY / "restore-0.3.1.tsv").read_text(encoding="ascii").splitlines():
        path, mode, expected, prior = row.split()
        allowed = tuple(prior.split(","))
        target = current[path]
        if (target.permissions != mode or not HASH.fullmatch(expected)
                or not all(value == "absent" or HASH.fullmatch(value) for value in allowed)
                or (target.stock_edits is not None and (target.after, target.before) != (expected, allowed[0]))):
            raise ValueError("Invalid v0.3.1 backup recipe")
        targets.append(replace(target, after=expected, allowed=allowed))
    if len(targets) != 37 or len({target.path for target in targets}) != len(targets):
        raise ValueError("Invalid v0.3.1 target set")
    return targets
