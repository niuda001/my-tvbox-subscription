import collections
import unittest

import build


class SourceGuardTest(unittest.TestCase):
    def test_known_wrong_sources_are_blocked_only_for_wrong_channel(self):
        feed = "\n".join([
            "CCTV-4,http://x.siauliairsavlt.pw/iptv/4/index.m3u8",
            "CCTV-4,http://good.test/cctv4.m3u8",
            "CGTN,http://x.siauliairsavlt.pw/iptv/9/index.m3u8",
            "CGTN,http://good.test/cgtn.m3u8",
            "CCTV-8,http://bad.test/gslb/zbdq5.m3u8?id=cctv8k",
            "CCTV-8,http://good.test/cctv8hd.m3u8",
            "CCTV-8K,http://good.test/cctv8k.m3u8",
            "东方卫视,http://222.90.21.30:9901/hls/20/index.m3u8",
            "东方卫视,http://good.test/dfws.m3u8",
            "山东卫视,http://222.90.21.30:9901/hls/26/index.m3u8",
            "山东卫视,http://good.test/sdws.m3u8",
            "陕西卫视,http://bad.test/gitv_live/G_SHANXI-HQ/G_SHANXI-HQ.m3u8",
            "山西卫视,http://bad.test/gitv_live/G_SHANXI-HQ/G_SHANXI-HQ.m3u8",
            "新疆卫视,http://218.84.12.186:8001/hls/main/playlist.m3u8?zxinjd;"
            "http://218.84.12.186:8001/hls/main/playlist.m3u8zxinjd",
            "新疆卫视,http://good.test/xjws.m3u8",
            "欢笑剧场4K,http://bad.test/live/hxjchd.m3u8",
            "欢笑剧场4K,http://good.test/hx.m3u8",
        ])
        entries = build.collect([(feed, "test")])
        urls = collections.defaultdict(set)
        for entry in entries:
            urls[entry["ch"]].add(entry["url"])

        self.assertEqual(urls["CCTV-4"], {"http://good.test/cctv4.m3u8"})
        self.assertEqual(urls["CGTN"], {"http://good.test/cgtn.m3u8"})
        self.assertEqual(urls["CCTV-8"], {"http://good.test/cctv8hd.m3u8"})
        self.assertIn("http://good.test/cctv8k.m3u8", urls["CCTV-8K"])
        self.assertEqual(urls["东方卫视"], {"http://good.test/dfws.m3u8"})
        self.assertEqual(urls["山东卫视"], {"http://good.test/sdws.m3u8"})
        # Same URL is valid under 山西卫视, so it must remain there.
        self.assertEqual(urls["山西卫视"],
                         {"http://bad.test/gitv_live/G_SHANXI-HQ/G_SHANXI-HQ.m3u8"})
        self.assertNotIn("陕西卫视", [ch for ch, v in urls.items() if v])
        self.assertEqual(urls["新疆卫视"], {"http://good.test/xjws.m3u8"})
        self.assertEqual(urls["欢笑剧场4K"], {"http://good.test/hx.m3u8"})

    def test_malformed_url_with_repeated_scheme_is_skipped(self):
        feed = "\n".join([
            "CCTV-17,http://bad.test/a.m3u8;http://bad.test/b.m3u8",
            "CCTV-17,http://good.test/cctv17.m3u8",
        ])
        entries = build.collect([(feed, "test")])
        self.assertEqual([e["url"] for e in entries], ["http://good.test/cctv17.m3u8"])


if __name__ == "__main__":
    unittest.main()
