import unittest
from unittest.mock import patch

import build
import hls
import refresh_extras


class ChannelFilterTest(unittest.TestCase):
    def test_laggy_channels_are_not_published(self):
        base = dict(w=3840, h=2160, scan="p", codec="hevc", depth=10,
                    hdr="HLG", fps=50, mbps=40, ms=100, download_mbps=200,
                    host="tv.test", logo="")
        entries = [
            dict(base, ch="CCTV-4K", grp="央视4K", url="https://tv.test/4k"),
            dict(base, ch="河北卫视4K", grp="卫视4K", url="https://tv.test/hebei4k"),
            dict(base, ch="广东卫视4K", grp="卫视4K", url="https://tv.test/gd4k"),
            dict(base, ch="CCTV-1", grp="央视", w=1920, h=1080, codec="h264",
                 depth=8, hdr="", fps=25, mbps=4, download_mbps=20,
                 url="https://tv.test/1"),
        ]
        with patch("build.confirm_live", side_effect=lambda e, _: e):
            picked, _ = build.select_live(entries, 1, 2, 5)
        self.assertEqual(sorted(picked), ["CCTV-1"])
        self.assertEqual(picked["CCTV-1"][0]["url"], "https://tv.test/1")

    def test_refresh_extras_blocks_laggy_channels(self):
        self.assertTrue(refresh_extras.is_blocked_key("河北卫视4K"))
        self.assertTrue(refresh_extras.is_blocked_key("CCTV-4K"))
        self.assertFalse(refresh_extras.is_blocked_key("河北卫视"))

    def test_confirm_live_does_not_reject_by_remote_speed(self):
        # GitHub 云端在海外测速，不能据此判定国内源慢速，避免把国内快源误换掉。
        first = hls.Playlist("redirect", "old.ts", 2, "old.ts", 10, 2)
        second = hls.Playlist("redirect", "new.ts", 2, "new.ts", 11, 2)
        entry = dict(url="published", playlist=first, observed=-5, ch="CCTV-1",
                     w=1920, h=1080, scan="p", mbps=4)
        info = dict(w=1920, h=1080, scan="p", mbps=4, download_mbps=1, slow=True)
        with patch("hls.playlist", return_value=second), \
             patch("hls.inspect_segment", return_value=info):
            self.assertEqual(build.confirm_live(entry, 5)["tier"], "ok")


if __name__ == "__main__":
    unittest.main()
