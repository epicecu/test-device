# SPDX-License-Identifier: Apache-2.0
"""Drive the actual Test Device firmware model via its native Common 2 pipe."""

from hashlib import sha256
from struct import Struct, pack
import subprocess
import sys
import unittest


RECEIVER = sys.argv.pop(1)
STATUS = Struct("<4sBBHI16sIII32s")
ZERO = bytes(32)
ID = bytes(range(16))
OTHER = bytes(reversed(ID))


def packet(code, operation, offset=0, body=b"", transfer=ID):
    return pack("<4sB16sII", b"PFW1", code, transfer, operation, offset) + body


def begin(image, transfer=ID, product=1001):
    body = pack("<II32s", product, len(image), sha256(image).digest())
    return packet(1, 1, body=body, transfer=transfer)


def responses(*commands):
    pipe = b"".join(pack("<H", len(c)) + c for c in commands)
    result = subprocess.run(
        [RECEIVER], input=pipe, stdout=subprocess.PIPE, check=True, timeout=10
    )
    return list(STATUS.iter_unpack(result.stdout))


class ReceiptTests(unittest.TestCase):
    def test_known_vector_and_retry(self):
        start = begin(b"abc")
        write = packet(2, 2, body=b"abc")
        finish = packet(3, 3, 3)
        actual = responses(b"", start, start, write, write, finish, finish, b"")
        idle = (b"PFW1", 0, 0, 128, 1001, bytes(16), 0, 0, 0, ZERO)
        active = (b"PFW1", 1, 0, 128, 1001, ID, 1, 0, 3, ZERO)
        written = (b"PFW1", 1, 0, 128, 1001, ID, 2, 3, 3, ZERO)
        verified = (b"PFW1", 2, 0, 128, 1001, ID, 3, 3, 3, sha256(b"abc").digest())
        self.assertEqual(actual, [idle, active, active, written, written] + [verified] * 3)
        self.assertEqual(responses(b""), [idle])  # Simulated reset.

    def test_interruption_conflicts_and_corruption(self):
        commands = [
            b"invalid",
            begin(b"abc", product=1002),
            begin(b"abc"),
            begin(b"abc", OTHER),
            packet(2, 3, body=b"abc"),
            packet(2, 2, 2, b"abc"),
            packet(2, 2, body=b"ab"),
            packet(3, 2),
            packet(4, 2),
            begin(b"abc"),
            begin(b"abc", OTHER),
            packet(2, 2, 0, b"abd", OTHER),
            packet(2, 2, 0, b"abc", OTHER),
            packet(3, 3, 3, transfer=OTHER),
        ]
        actual = responses(*commands)
        self.assertEqual([s[2] for s in actual], [1, 6, 0, 2, 3, 3, 4, 4, 0, 3, 0, 0, 3, 5])
        self.assertEqual(actual[8][1], 3)
        self.assertEqual(actual[-1][1], 4)
        self.assertEqual(actual[-1][9], sha256(b"abd").digest())

    def test_exact_and_partial_chunks_up_to_limit(self):
        for length in (128, 129, 1024 * 1024):
            with self.subTest(length=length):
                image = bytes(range(256)) * (length // 256) + bytes(range(length % 256))
                writes = [
                    packet(2, 2 + offset // 128, offset, image[offset:offset + 128])
                    for offset in range(0, length, 128)
                ]
                actual = responses(begin(image), *writes, packet(3, len(writes) + 2, length))
                self.assertEqual(len(actual), len(writes) + 2)
                for index, status in enumerate(actual[:-1]):
                    self.assertEqual(status[1:3], (1, 0))
                    self.assertEqual(status[6:9], (index + 1, min(index * 128, length), length))
                    self.assertEqual(status[9], ZERO)
                self.assertEqual(actual[-1][1:3], (2, 0))
                self.assertEqual(actual[-1][9], sha256(image).digest())

    def test_invalid_pipe_records_fail(self):
        for malformed in (b"\x00", b"\x02\x00x", pack("<H", 158) + bytes(158)):
            run = subprocess.run([RECEIVER], input=malformed, capture_output=True, timeout=5)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(run.stdout, b"")


if __name__ == "__main__":
    unittest.main()
