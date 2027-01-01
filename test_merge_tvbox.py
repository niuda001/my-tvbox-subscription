import tempfile
import unittest
from pathlib import Path

import merge_tvbox


class MergeTvboxTest(unittest.TestCase):
    def test_channel_keys_normalize_old_and_new_names(self):
        self.assertEqual(merge_tvbox.channel_key("CCTV-1 综合"), "CCTV-1")
        self.assertEqual(merge_tvbox.channel_key("CCTV-1"), "CCTV-1")
        self.assertEqual(merge_tvbox.channel_key("CCTV-5+ 体育赛事"), "CCTV-5+")
        self.assertEqual(merge_tvbox.channel_key("CCTV-4K 超高清"), "CCTV-4K")
        self.assertEqual(merge_tvbox.channel_key("CCTV8K"), "CCTV-8K")
        self.assertEqual(merge_tvbox.channel_key(
            "CCTV-8K [1920x1080p|H264|25fps|4.21Mbps|445ms]"), "CCTV-8K")
        self.assertEqual(merge_tvbox.channel_key("CCTV-4 欧洲"), "CCTV-4 欧洲")
        self.assertEqual(merge_tvbox.channel_key("CCTV-4 美洲"), "CCTV-4 美洲")
        self.assertNotEqual(merge_tvbox.channel_key("CCTV-4 欧洲"),
                            merge_tvbox.channel_key("CCTV-4 中文国际"))
        self.assertEqual(merge_tvbox.channel_key("江苏卫视 4K"), "江苏卫视4K")
        self.assertEqual(merge_tvbox.channel_key("南国都市4K"), "南国都市")

    def test_merge_keeps_one_line_per_channel_and_maps_names(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "1080p.m3u").write_text(
                "#EXTM3U\n"
                '#EXTINF:-1 tvg-name="CCTV-1" group-title="央视",CCTV-1 [1920x1080p|H264]\n'
                "https://fresh.test/cctv1\n"
                '#EXTINF:-1 tvg-name="中国教育1" group-title="卫视",中国教育1 [1920x1080p|H264]\n'
                "https://fresh.test/cetv1\n"
                '#EXTINF:-1 tvg-name="南国都市4K" group-title="卫视",南国都市4K [1920x1080p|H264]\n'
                "https://fresh.test/nanguo\n"
                '#EXTINF:-1 tvg-name="CGTN" group-title="央视",CGTN [1920x1080p|H264]\n'
                "https://fresh.test/cgtn\n",
                encoding="utf-8",
            )
            (root / "4k.m3u").write_text(
                "#EXTM3U\n"
                '#EXTINF:-1 group-title="卫视4K",河北卫视4K [3840x2160p|H264]\n'
                "https://fresh.test/hebei4k\n",
                encoding="utf-8",
            )
            seed = root / "extra.m3u"
            seed.write_text(
                "#EXTM3U\n"
                '#EXTINF:-1 group-title="央视频道",CCTV-老故事\n'
                "http://legacy.test/old$IPTV源\n"
                '#EXTINF:-1 group-title="4K专区",贵州卫视 4K\n'
                "https://legacy.test/gz4k$IPTV源\n"
                '#EXTINF:-1 group-title="卫视地方",上虞新闻综合 [1920x1080p|H264]\n'
                "http://legacy.test/shangyu$IPTV源\n",
                encoding="utf-8",
            )
            order = root / "order.txt"
            order.write_text(
                "CCTV-1\nCCTV-老故事\n中国教育1\n上虞新闻综合\n南国都市\n贵州卫视4K\n",
                encoding="utf-8",
            )
            merge_tvbox.main([
                "--out", str(root), "--seed", str(seed), "--order", str(order),
            ])
            lines = (root / "tvbox.m3u").read_text(encoding="utf-8").splitlines()

        entries = {}
        current = None
        for line in lines[1:]:
            if line.startswith("#EXTINF"):
                attrs = dict(merge_tvbox.re.findall(r'([\w-]+)="([^"]*)"', line))
                current = (attrs["group-title"], line.split(",", 1)[1])
            elif line.startswith("http"):
                entries[current[1]] = (current[0], line)
                current = None

        self.assertEqual(lines[0], "#EXTM3U")
        self.assertEqual(len(entries), 8)
        self.assertEqual(
            [line for line in lines if line.startswith("#EXTINF")].__len__(), 8
        )
        self.assertEqual(entries["CCTV-1 综合"],
                         ("央视频道", "https://fresh.test/cctv1$GitHub"))
        self.assertEqual(entries["中国教育1"],
                         ("其他频道", "https://fresh.test/cetv1$GitHub"))
        self.assertEqual(entries["南国都市"],
                         ("卫视地方", "https://fresh.test/nanguo$GitHub"))
        self.assertEqual(entries["CGTN"],
                         ("央视频道", "https://fresh.test/cgtn$GitHub"))
        self.assertEqual(entries["河北卫视 4K"],
                         ("4K专区", "https://fresh.test/hebei4k$GitHub"))
        self.assertEqual(entries["CCTV-老故事"],
                         ("央视频道", "http://legacy.test/old$IPTV源"))
        self.assertEqual(entries["贵州卫视 4K"],
                         ("4K专区", "https://legacy.test/gz4k$IPTV源"))
        self.assertEqual(entries["上虞新闻综合"],
                         ("卫视地方", "http://legacy.test/shangyu$IPTV源"))
        self.assertNotIn("南国都市4K", entries)


if __name__ == "__main__":
    unittest.main()
