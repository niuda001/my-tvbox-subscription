import collections
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import build


class AptvOutputTest(unittest.TestCase):
    def test_channel_ids_match_aptv_epg(self):
        expected = {
            "CCTV-1": "CCTV1",
            "CCTV-17": "CCTV17",
            "CCTV-5+": "CCTV5PLUS",
            "CCTV-4K": "CCTV4K",
            "CCTV-8K": "CCTV8K",
            "CGTN": "CGTN",
            "CGTN 纪录": "CGTN纪录",
            "河北卫视4K": "河北4K",
            "广东卫视4K": "广东卫视4K",
            "大湾区卫视": "大湾区卫视",
        }
        for channel, epg_id in expected.items():
            with self.subTest(channel=channel):
                self.assertEqual(build.aptv_channel_id(channel), epg_id)

    def test_write_aptv_playlist(self):
        items = [
            {"ch": "CCTV-1", "grp": "央视", "w": 1920, "h": 1080, "scan": "p",
             "logo": "https://tv.test/logo.png", "url": "https://tv.test/cctv1"},
            {"ch": "CCTV-5+", "grp": "央视", "w": 1920, "h": 1080, "scan": "p",
             "logo": "", "url": "https://tv.test/cctv5p"},
            {"ch": "河北卫视4K", "grp": "卫视4K", "w": 3840, "h": 2160, "scan": "p",
             "logo": "", "url": "https://tv.test/hebei4k"},
        ]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "aptv.m3u"
            build.write_aptv_playlist(path, items)
            lines = path.read_text(encoding="utf-8").splitlines()

        self.assertEqual(
            lines[0],
            '#EXTM3U x-tvg-url="https://epg.aptv.app/pp.xml.gz,https://epg.aptv.app/xml"',
        )
        self.assertEqual(lines[1], "#EXT-X-APP APTV")
        self.assertEqual(lines[2], "#EXT-X-APTV-TYPE remote")
        self.assertEqual(len(lines), 3 + 2 * len(items))
        self.assertEqual(lines[4], "https://tv.test/cctv1")
        self.assertEqual(lines[6], "https://tv.test/cctv5p")
        self.assertEqual(lines[8], "https://tv.test/hebei4k")
        self.assertIn('tvg-id="CCTV1"', lines[3])
        self.assertIn('tvg-name="CCTV-1"', lines[3])
        self.assertIn('tvg-logo="https://tv.test/logo.png"', lines[3])
        self.assertTrue(lines[3].endswith('group-title="央视",CCTV-1'))
        self.assertIn('tvg-id="CCTV5PLUS"', lines[5])
        self.assertNotIn("tvg-logo=", lines[5])
        self.assertIn('tvg-id="河北4K"', lines[7])
        self.assertTrue(lines[7].endswith('group-title="4K/8K",河北卫视4K'))
        self.assertNotIn("1920x1080", "\n".join(lines))

    def test_publish_writes_combined_tvbox_and_aptv_with_only_published_entries(self):
        def entry(channel, group, width, height, scan, url):
            return {
                "ch": channel, "grp": group, "w": width, "h": height, "scan": scan,
                "codec": "h264", "depth": 8, "hdr": "", "fps": 25, "mbps": 4.0,
                "ms": 100, "slow": False, "url": url, "logo": "",
            }

        picked = {
            "CCTV-1": [entry("CCTV-1", "央视", 1920, 1080, "p", "https://tv.test/cctv1")],
            "CCTV-5+": [entry("CCTV-5+", "央视", 1920, 1080, "i", "https://tv.test/cctv5p")],
            "河北卫视4K": [
                entry("河北卫视4K", "卫视4K", 3840, 2160, "p", "https://tv.test/hebei4k")
            ],
        }
        counts = collections.Counter(decoded=3, unreachable=0, http=0, invalid=0, skipped=0)
        with tempfile.TemporaryDirectory() as folder:
            args = SimpleNamespace(out=folder, epg="https://tv.test/epg.xml")
            build.publish(args, picked, counts, 3, [])
            output = Path(folder)
            self.assertTrue((output / "1080p.m3u").exists())
            self.assertTrue((output / "4k.m3u").exists())
            self.assertTrue((output / "tvbox.m3u").exists())
            aptv = (output / "aptv.m3u").read_text(encoding="utf-8")
            tvbox = (output / "tvbox.m3u").read_text(encoding="utf-8")

        self.assertEqual(aptv.count("#EXTINF"), 2)
        self.assertIn("CCTV-1", aptv)
        self.assertIn("河北卫视4K", aptv)
        self.assertNotIn("CCTV-5+", aptv)
        self.assertEqual(tvbox.count("#EXTINF"), 2)
        self.assertIn("CCTV-1 [1920x1080p|", tvbox)
        self.assertIn("河北卫视4K [3840x2160p|", tvbox)
        self.assertNotIn("CCTV-5+", tvbox)


if __name__ == "__main__":
    unittest.main()
