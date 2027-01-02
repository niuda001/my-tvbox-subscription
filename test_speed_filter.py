import unittest
from unittest.mock import patch

import build
import hls
import refresh_extras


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

    def test_laggy_channels_are_not_published(self):
        entry = dict(ch="CCTV-4K", grp="央视4K", w=3840, h=2160, scan="p", codec="hevc",
                     depth=10, hdr="HLG", fps=50, mbps=40, ms=100, download_mbps=200,
                     url="https://tv.test/4k", host="tv.test", logo="")
        ok = dict(entry, ch="CCTV-1", grp="央视", w=1920, h=1080, codec="h264",
                  depth=8, hdr="", fps=25, mbps=4, download_mbps=20, url="https://tv.test/1")
        with patch("build.confirm_live", side_effect=lambda e, _: e):
            picked, _ = build.select_live([entry, ok], 1, 2, 5)
        self.assertNotIn("CCTV-4K", picked)
        self.assertIn("CCTV-1", picked)
        self.assertTrue(refresh_extras.is_blocked_key("河北卫视4K"))
        self.assertFalse(refresh_extras.is_blocked_key("河北卫视"))


if __name__ == "__main__":
    unittest.main()
