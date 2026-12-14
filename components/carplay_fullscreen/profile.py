"""Firmware-specific recipe for the CarPlay fullscreen component."""

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

DIRECTORY = Path(__file__).resolve().parent
FIRMWARE = "44.07.33.32"
SERVICE = "nac-carplay-sidebar-picking.service"


def sha(data):
    return hashlib.sha256(data).hexdigest()


class ProfileError(ValueError):
    def __init__(self, message, path):
        super().__init__(message)
        self.path = path


@dataclass(frozen=True)
class Target:
    path: str
    permissions: str
    before: str
    after: str
    helper: bytes = b""
    size: int = 0
    edits: tuple = ()

    @property
    def allowed(self):
        return (self.before,)

    def materialize(self, read):
        if self.before == "absent":
            return self.helper

        data = read(self.path)
        digest = sha(data)
        if digest == self.after:
            return data
        if digest != self.before:
            raise ProfileError("Unexpected firmware file at {path}.", self.path)

        parts = []
        cursor = 0
        for start, end, replacement in self.edits:
            parts.extend((data[cursor:start], replacement))
            cursor = end
        parts.append(data[cursor:])
        result = b"".join(parts)
        if len(data) != self.size or sha(result) != self.after:
            raise ProfileError("Patch output failed SHA-256 verification at {path}.", self.path)
        return result


def load_targets():
    rows = json.loads((DIRECTORY / f"{FIRMWARE}.json").read_text(encoding="utf-8"))
    targets = []

    def digest(value):
        return bool(re.fullmatch(r"[0-9a-f]{64}", value))

    for row in rows:
        path, perms, before, after = (row[key] for key in ("path", "permissions", "before", "after"))
        if (not re.fullmatch(r"[a-zA-Z0-9_./-]+", path) or path.startswith("/")
                or PurePosixPath(path).as_posix() != path or ".." in PurePosixPath(path).parts
                or not digest(after)):
            raise ValueError("Invalid recipe path or hash")
        if row.get("guard") is True and before == after and perms == "preserve":
            target = Target(path, perms, before, after)
        elif before == "absent" and perms in {"644", "755"}:
            if row["helper"] != PurePosixPath(path).name:
                raise ValueError("Invalid helper filename")
            helper = (DIRECTORY / "helpers" / row["helper"]).read_bytes()
            if sha(helper) != after:
                raise ProfileError("Bundled helper failed SHA-256 verification at {path}.", path)
            target = Target(path, perms, before, after, helper=helper)
        elif digest(before) and before != after and perms == "preserve":
            size = row["size"]
            encoding = row["encoding"]
            if type(size) is not int or size < 1:
                raise ValueError("Invalid stock file size")
            if encoding not in {"utf-8", "hex"}:
                raise ValueError("Invalid patch encoding")
            cursor = 0
            edits = []
            for start, end, encoded in row["edits"]:
                if type(start) is not int or type(end) is not int or not cursor <= start <= end <= size:
                    raise ValueError("Invalid patch offsets")
                replacement = bytes.fromhex(encoded) if encoding == "hex" else encoded.encode("utf-8")
                edits.append((start, end, replacement))
                cursor = end
            if not edits:
                raise ValueError("Empty patch")
            target = Target(path, perms, before, after, size=size, edits=tuple(edits))
        else:
            raise ValueError("Invalid recipe target")
        targets.append(target)
    if len(targets) != 12 or len({item.path for item in targets}) != 12:
        raise ValueError("Invalid target set")
    if sum(item.before == item.after for item in targets) != 1:
        raise ValueError("Invalid guard count")
    return targets
