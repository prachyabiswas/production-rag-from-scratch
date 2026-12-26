"""One key per matter. Destroy the key, and every copy of the files is unreadable, backups too."""
import json
import os
import pathlib

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class Gone(Exception):
    """There is no key any more, so there is no text any more."""


def _seal(key, data, label):
    nonce = os.urandom(12)
    return nonce + AESGCM(key).encrypt(nonce, data, label)


def _unseal(key, blob, label):
    try:
        return AESGCM(key).decrypt(blob[:12], blob[12:], label)
    except InvalidTag:
        raise Gone from None


class Master:
    """Stands in for a key device: it seals and unseals, and never hands its keys out.
    A real device keeps them in hardware. This one forgets them when the program ends."""

    def __init__(self):
        self._slots = {}

    def new_slot(self):
        slot = max(self._slots, default=0) + 1
        self._slots[slot] = AESGCM.generate_key(256)
        return slot

    def keep_only(self, slot):
        self._slots = {slot: self._slots[slot]}

    def seal(self, slot, data):
        return bytes([slot]) + _seal(self._slots[slot], data, b"key table")

    def unseal(self, blob):
        if blob[0] not in self._slots:
            raise Gone
        return _unseal(self._slots[blob[0]], blob[1:], b"key table")


class KeyTable:
    """All matter keys in one small file, sealed by the master key."""

    def __init__(self, path, master):
        self.path, self.master = pathlib.Path(path), master
        if self.path.exists():
            self.master.unseal(self.path.read_bytes())          # fail now, not at the first question
            self.master.keep_only(self.path.read_bytes()[0])    # finish an interrupted `forget`
        else:
            self._write({}, self.master.new_slot())

    def _read(self):
        return json.loads(self.master.unseal(self.path.read_bytes()))

    def _write(self, table, slot):
        """Write beside the old file, force it to the disk, then swap the names in one step."""
        new = self.path.with_suffix(".new")
        with open(new, "wb") as f:
            f.write(self.master.seal(slot, json.dumps(table).encode()))
            f.flush(); os.fsync(f.fileno())
        os.replace(new, self.path)

    def add(self, matter):
        table = self._read()
        table.setdefault(matter, AESGCM.generate_key(256).hex())
        self._write(table, self.path.read_bytes()[0])

    def _key(self, matter):
        try:
            return bytes.fromhex(self._read()[matter])
        except KeyError:
            raise Gone from None

    def seal(self, matter, data):
        """The matter's name is part of the seal: a file cannot be passed off as another matter's."""
        return _seal(self._key(matter), data, matter.encode())

    def unseal(self, matter, blob):
        return _unseal(self._key(matter), blob, matter.encode())

    def forget(self, matter):
        """New table without this key, under a NEW master key. Then the old master key is destroyed,
        so an old copy of the table, on a backup for example, opens for nobody."""
        table = self._read()
        table.pop(matter, None)
        slot = self.master.new_slot()
        self._write(table, slot)                                # a crash here loses nothing
        self.master.keep_only(slot)
