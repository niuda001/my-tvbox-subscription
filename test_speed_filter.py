import unittest
from unittest.mock import patch

import build
import hls


class SpeedFilterTest(unittest.TestCase):
    def _confirm(self, info):
        first = hls.Playlist("redirect", "old.ts", 2, "old.ts", 10, 2)
        second = hls.Playlist("redirect", "new.ts", 2, "new.ts", 11, 2)
        entry = dict(url="published", playlist=first, observed=-5, ch="CCTV-4K",
                     w=3840, h=2160, scan="p", mbps=40)
        with patch("hls.playlist", return_value=second), \
             patch("hls.inspect_segment", return_value=info):
            return build.confirm_live(entry, 5)

    def test_rejects_stream_flagged_slow(self):
        info = dict(w=3840, h=2160, scan="p", mbps=40, download_mbps=20, slow=True)
        self.assertIsNone(self._confirm(info))

    def test_rejects_stream_without_enough_headroom(self):
        info = dict(w=3840, h=2160, scan="p", mbps=40, download_mbps=44, slow=False)
        self.assertIsNone(self._confirm(info))

    def test_accepts_fast_stream(self):
        info = dict(w=3840, h=2160, scan="p", mbps=40, download_mbps=80, slow=False)
        self.assertEqual(self._confirm(info)["tier"], "ok")

    def test_speed_helper(self):
        self.assertTrue(build.has_enough_speed({"mbps": 8, "download_mbps": 12}))
        self.assertFalse(build.has_enough_speed({"mbps": 8, "download_mbps": 10}))
        self.assertFalse(build.has_enough_speed({"mbps": 40, "download_mbps": 8}))
        self.assertTrue(build.has_enough_speed({"mbps": 0, "download_mbps": 0}))


if __name__ == "__main__":
    unittest.main()
