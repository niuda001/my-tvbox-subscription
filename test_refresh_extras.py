from collections import defaultdict
import unittest

import merge_tvbox
import refresh_extras


class RefreshExtrasTest(unittest.TestCase):
    def test_source_kind(self):
        self.assertEqual(refresh_extras.source_kind(
            "https://raw.githubusercontent.com/Supprise0901/TVBox_live/main/live.txt"), "provider")
        self.assertEqual(refresh_extras.source_kind(
            "https://raw.githubusercontent.com/best-fan/iptv-sources/main/cn_all.m3u8"), "bestfan")
        self.assertEqual(refresh_extras.source_kind(
            "https://raw.githubusercontent.com/zxb7500644/tv-source/main/output/all.m3u"),
            "zxb7500644")
        self.assertEqual(refresh_extras.source_kind("https://example.test/a.m3u"), "other")

    def test_sort_prefers_fastest_at_usable_resolution(self):
        slow = {"url": "slow", "h": 1080, "download_mbps": 5, "ms": 100}
        fast = {"url": "fast", "h": 1080, "download_mbps": 9, "ms": 200}
        low = {"url": "low", "h": 720, "download_mbps": 30, "ms": 50}
        ordered = refresh_extras.sort_candidates([slow, fast, low], "卫视地方")
        self.assertEqual([item["url"] for item in ordered], ["fast", "slow", "low"])

    def test_sort_prefers_4k_then_falls_back_by_height(self):
        uhd = {"url": "uhd", "h": 2160, "download_mbps": 4, "ms": 300}
        hd = {"url": "hd", "h": 1080, "download_mbps": 20, "ms": 50}
        low = {"url": "low", "h": 720, "download_mbps": 40, "ms": 20}
        self.assertEqual(
            [item["url"] for item in refresh_extras.sort_candidates([low, hd, uhd], "4K专区")],
            ["uhd", "hd", "low"],
        )

    def test_accepts_only_1080p_plus_progressive_with_speed(self):
        good = {"w": 1920, "h": 1080, "scan": "p", "mbps": 4, "download_mbps": 6}
        uhd = {"w": 3840, "h": 2160, "scan": "p", "mbps": 20, "download_mbps": 30}
        low = {"w": 1280, "h": 720, "scan": "p", "mbps": 2, "download_mbps": 8}
        interlaced = {"w": 1920, "h": 1080, "scan": "i", "mbps": 4, "download_mbps": 8}
        slow = {"w": 1920, "h": 1080, "scan": "p", "mbps": 8, "download_mbps": 3}
        borderline = {"w": 1920, "h": 1080, "scan": "p", "mbps": 8, "download_mbps": 10}
        fast = {"w": 1920, "h": 1080, "scan": "p", "mbps": 8, "download_mbps": 12}
        self.assertTrue(refresh_extras.is_acceptable(good))
        self.assertTrue(refresh_extras.is_acceptable(uhd))
        self.assertFalse(refresh_extras.is_acceptable(low))
        self.assertFalse(refresh_extras.is_acceptable(interlaced))
        self.assertFalse(refresh_extras.is_acceptable(slow))
        self.assertFalse(refresh_extras.is_acceptable(borderline))
        self.assertTrue(refresh_extras.is_acceptable(fast))

    def test_dynamic_names_are_cleaned_and_main_channels_excluded(self):
        catalog, candidates = {}, defaultdict(list)
        row = {
            "source": "provider", "group": "组播线路",
            "name": "CCTV-1 [1920x1080p|H264|4.2Mbps]",
            "url": "http://example.test/cctv1.m3u8",
        }
        included = refresh_extras.add_classified(
            catalog, candidates, {"CCTV-1"}, row, "provider", row["name"], row["url"],
        )
        self.assertFalse(included)
        self.assertEqual(catalog, {})

        row.update(name="地方测试台 [1920x1080p|H264|4.2Mbps]",
                   url="http://example.test/local.m3u8")
        included = refresh_extras.add_classified(
            catalog, candidates, {"CCTV-1"}, row, "provider", row["name"], row["url"],
        )
        self.assertTrue(included)
        key = merge_tvbox.channel_key("地方测试台")
        self.assertIn(key, catalog)
        self.assertEqual(catalog[key]["name"], "地方测试台")
        self.assertEqual(len(candidates[key]), 1)


if __name__ == "__main__":
    unittest.main()
