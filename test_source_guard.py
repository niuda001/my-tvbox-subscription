import collections
import unittest
from unittest.mock import patch

import build


class SourceGuardTest(unittest.TestCase):
    def test_known_wrong_sources_are_blocked_only_for_wrong_channel(self):
        feed = "\n".join([
            "CCTV-4,http://x.siauliairsavlt.pw/iptv/4/index.m3u8",
            "CCTV-4,https://h5.wcetv.com/hls/cctv4.m3u8",
            "CCTV-4,http://good.test/cctv4.m3u8",
            "CGTN,http://x.siauliairsavlt.pw/iptv/9/index.m3u8",
            "CGTN,http://d029dcec.kazmazpaz.ru/iptv/xxx/830/index.m3u8",
            "CGTN,http://good.test/cgtn.m3u8",
            "CCTV-14,https://event.pull.hebtv.com/jishi/cp2.m3u8",
            "CCTV-14,http://good.test/cctv14.m3u8",
            "CCTV-8,http://bad.test/gslb/zbdq5.m3u8?id=cctv8k",
            "CCTV-8,http://good.test/cctv8hd.m3u8",
            "CCTV-8K,http://good.test/cctv8k.m3u8",
            "中国教育1,http://h5.wcetv.com/hls/wcetv318.m3u8",
            "中国教育1,http://good.test/cetv1.m3u8",
            "东方卫视,http://222.90.21.30:9901/hls/20/index.m3u8",
            "东方卫视,http://good.test/dfws.m3u8",
            "山东卫视,http://222.90.21.30:9901/hls/26/index.m3u8",
            "山东卫视,http://good.test/sdws.m3u8",
            "广东卫视,http://173.208.234.146/live/nfws.m3u8",
            "广东卫视,http://good.test/gdws.m3u8",
            "大湾区卫视,http://173.208.234.146/live/nfws.m3u8",
            "大湾区卫视,http://good.test/dwqws.m3u8",
            "湖北卫视,http://222.90.21.30:9901/hls/19/index.m3u8",
            "湖北卫视,http://good.test/hbws.m3u8",
            "陕西卫视,http://bad.test/gitv_live/G_SHANXI-HQ/G_SHANXI-HQ.m3u8",
            "陕西卫视,http://bad.test/3m1080p/sxwshd.m3u8",
            "陕西卫视,http://good.test/snws.m3u8",
            "山西卫视,http://bad.test/gitv_live/G_SHANXI-HQ/G_SHANXI-HQ.m3u8",
            "山西卫视,http://good.test/sxwshd.m3u8",
            "新疆卫视,http://218.84.12.186:8001/hls/main/playlist.m3u8?zxinjd;"
            "http://218.84.12.186:8001/hls/main/playlist.m3u8zxinjd",
            "新疆卫视,http://good.test/xjws.m3u8",
            "欢笑剧场4K,http://bad.test/live/hxjchd.m3u8",
            "欢笑剧场4K,http://good.test/hx.m3u8",
            "内蒙古卫视,http://play1-qk.nmtv.cn/live/1769652018126032.m3u8",
            "内蒙古卫视,http://good.test/nmgws.m3u8",
            "内蒙古蒙古语卫视,http://good.test/nmg-mongol.m3u8",
        ])
        entries = build.collect([(feed, "test")])
        urls = collections.defaultdict(set)
        for entry in entries:
            urls[entry["ch"]].add(entry["url"])

        self.assertEqual(urls["CCTV-4"], {"http://good.test/cctv4.m3u8"})
        self.assertEqual(urls["CGTN"], {"http://good.test/cgtn.m3u8"})
        self.assertEqual(urls["CCTV-14"], {"http://good.test/cctv14.m3u8"})
        self.assertEqual(urls["CCTV-8"], {"http://good.test/cctv8hd.m3u8"})
        self.assertIn("http://good.test/cctv8k.m3u8", urls["CCTV-8K"])
        self.assertEqual(urls["中国教育1"], {"http://good.test/cetv1.m3u8"})
        self.assertEqual(urls["东方卫视"], {"http://good.test/dfws.m3u8"})
        self.assertEqual(urls["山东卫视"], {"http://good.test/sdws.m3u8"})
        self.assertEqual(urls["广东卫视"], {"http://good.test/gdws.m3u8"})
        self.assertEqual(urls["大湾区卫视"], {
            "http://173.208.234.146/live/nfws.m3u8",
            "http://good.test/dwqws.m3u8",
        })
        self.assertEqual(urls["湖北卫视"], {"http://good.test/hbws.m3u8"})
        # G_SHANXI-HQ 实际是陕西卫视；sxwshd/sxws 才是山西卫视。
        self.assertEqual(urls["陕西卫视"], {
            "http://bad.test/gitv_live/G_SHANXI-HQ/G_SHANXI-HQ.m3u8",
            "http://good.test/snws.m3u8",
        })
        self.assertEqual(urls["山西卫视"], {"http://good.test/sxwshd.m3u8"})
        self.assertEqual(urls["新疆卫视"], {"http://good.test/xjws.m3u8"})
        self.assertEqual(urls["欢笑剧场4K"], {"http://good.test/hx.m3u8"})
        self.assertEqual(urls["内蒙古卫视"], {"http://good.test/nmgws.m3u8"})
        self.assertNotIn("内蒙古蒙古语卫视", urls)

    def test_mongolian_channel_is_not_folded_into_inner_mongolia(self):
        self.assertEqual(build.canon("内蒙古蒙古语卫视"), (None, None))
        self.assertEqual(build.canon("内蒙古卫视"), ("内蒙古卫视", "卫视"))

    def test_fast_source_entries_get_priority(self):
        entries = build.collect([
            ("CCTV-1,http://fast.test/cctv1.m3u8", build.FAST_SOURCE),
            ("CCTV-2,http://normal.test/cctv2.m3u8", "https://example.test/other.m3u"),
        ])
        priority = {entry["ch"]: entry["feed_priority"] for entry in entries}
        self.assertEqual(priority, {"CCTV-1": 0, "CCTV-2": 1})

    def test_fast_source_wins_before_fallback_but_still_needs_confirmation(self):
        base = dict(
            ch="CCTV-4", grp="央视", w=1920, h=1080, codec="h264", scan="p",
            depth=8, hdr="", ms=1, mbps=5, fps=25, host="pref.test",
            media_host="pref.test", url="preferred", feed_priority=1,
        )
        fast = dict(base, host="fast.test", media_host="fast.test", url="fast", feed_priority=0)

        with patch.dict(build.PREFERRED_HOSTS, {"CCTV-4": ("pref.test",)}), \
             patch("build.confirm_live", side_effect=lambda entry, timeout: entry):
            picked, checked = build.select_live([base, fast], 1, 2, 1)
        self.assertEqual(picked["CCTV-4"][0]["url"], "fast")
        self.assertEqual(checked, 1)

        with patch.dict(build.PREFERRED_HOSTS, {"CCTV-4": ("pref.test",)}), \
             patch("build.confirm_live",
                   side_effect=lambda entry, timeout: None if entry["url"] == "fast" else entry):
            picked, checked = build.select_live([base, fast], 1, 2, 1)
        self.assertEqual(picked["CCTV-4"][0]["url"], "preferred")
        self.assertEqual(checked, 2)

    def test_malformed_url_with_repeated_scheme_is_skipped(self):
        feed = "\n".join([
            "CCTV-17,http://bad.test/a.m3u8;http://bad.test/b.m3u8",
            "CCTV-17,http://good.test/cctv17.m3u8",
        ])
        entries = build.collect([(feed, "test")])
        self.assertEqual([e["url"] for e in entries], ["http://good.test/cctv17.m3u8"])


if __name__ == "__main__":
    unittest.main()
