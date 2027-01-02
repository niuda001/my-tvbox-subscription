# 构建报告

2027-01-02 02:36 UTC ｜ 上游 15/15 ｜ 去重候选 2770 ｜ 解出音视频 1204 ｜ 复核 72 ｜ 保留 67 条 ｜ 频道 67 个

## 超高清实测

标有“缓冲风险”的线路在本次构建网络中分片采样下载速率低于分片码率，其他地区可能不同。

- CCTV-4K [3840x2160p|HEVC|50fps|10bit|HLG|41.81Mbps|8096ms|缓冲风险]
- 广东卫视4K [3840x2160p|HEVC|50fps|10bit|HLG|35.68Mbps|5550ms|缓冲风险]
- 江苏卫视4K [3840x2160p|H264|25fps|3.66Mbps|4029ms]
- 河北卫视4K [3840x2160p|H264|25fps|7.44Mbps|3381ms]
- 浙江卫视4K [3840x2160p|HEVC|50fps|7.4Mbps|2589ms]
- 深圳卫视4K [3840x2160p|H264|25fps|5.69Mbps|4238ms|缓冲风险]
- 苏州4K [3840x2160p|H264|25fps|9.73Mbps|3835ms]

## 各频道首选线路

以下各列来自同一条首选线路。耗时包含清单读取、分片采样和解码，码率按整段长度估算。检测结果只代表本次构建网络，不保证各地区都能播放。

| 频道 | 分组 | 保留源 | 分辨率 | 编码 | 帧率 | 分片码率 | 耗时 |
|---|---|---:|---|---|---:|---:|---:|
| CCTV-1 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.32 Mbps | 5243ms |
| CCTV-2 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.1 Mbps | 3670ms |
| CCTV-3 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.32 Mbps | 3753ms |
| CCTV-4 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.1 Mbps | 5164ms |
| CCTV-5 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.32 Mbps | 4820ms |
| CCTV-5+ | 央视 | 1 | 1920x1080p | H264  | 25 | 3.32 Mbps | 5318ms |
| CCTV-6 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.31 Mbps | 5298ms |
| CCTV-7 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.32 Mbps | 2623ms |
| CCTV-8 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.32 Mbps | 3893ms |
| CCTV-9 | 央视 | 1 | 1920x1080p | H264  | 25 | 4.36 Mbps | 3299ms |
| CCTV-10 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.32 Mbps | 3063ms |
| CCTV-11 | 央视 | 1 | 1920x1080p | H264  | 25 | 4.36 Mbps | 3053ms |
| CCTV-12 | 央视 | 1 | 1920x1080p | H264  | 25 | 4.42 Mbps | 3289ms |
| CCTV-13 | 央视 | 1 | 1920x1080p | H264  | 25 | 10.48 Mbps | 3340ms |
| CCTV-14 | 央视 | 1 | 1920x1080p | H264  | 25 | 9.15 Mbps | 3294ms |
| CCTV-15 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.98 Mbps | 4854ms |
| CCTV-16 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.54 Mbps | 255ms |
| CCTV-17 | 央视 | 1 | 1920x1080p | H264  | 25 | 4.4 Mbps | 3510ms |
| CCTV-4K | 央视4K | 1 | 3840x2160p | HEVC HLG | 50 | 41.81 Mbps | 8096ms |
| CCTV-8K | 央视 | 1 | 1920x1080p | H264  | 25 | 4.18 Mbps | 351ms |
| CGTN | 央视 | 1 | 1920x1080p | H264  | 25 | 4.2 Mbps | 640ms |
| CGTN 纪录 | 央视 | 1 | 1920x1080p | H264  | 30 | 5.25 Mbps | 1127ms |
| 三沙卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.17 Mbps | 287ms |
| 东南卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.38 Mbps | 3391ms |
| 东方卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 2.38 Mbps | 5762ms |
| 中国教育1 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.71 Mbps | 3686ms |
| 云南卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.34 Mbps | 3255ms |
| 兵团卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.59 Mbps | 250ms |
| 内蒙古卫视 | 卫视 | 1 | 720x576p | H264  | 25 | 3.3 Mbps | 2974ms |
| 北京卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.32 Mbps | 3454ms |
| 南国都市4K | 卫视 | 1 | 1920x1080p | H264  | 50 | 4.14 Mbps | 2967ms |
| 厦门卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 2.37 Mbps | 3642ms |
| 吉林卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.38 Mbps | 5243ms |
| 四川卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.36 Mbps | 4859ms |
| 大湾区卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.78 Mbps | 263ms |
| 天津卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 8.3 Mbps | 8791ms |
| 宁夏卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.17 Mbps | 228ms |
| 安徽卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.34 Mbps | 5296ms |
| 山东卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.26 Mbps | 366ms |
| 山西卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.59 Mbps | 1035ms |
| 广东卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.33 Mbps | 4081ms |
| 广东卫视4K | 卫视4K | 1 | 3840x2160p | HEVC HLG | 50 | 35.68 Mbps | 5550ms |
| 广西卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.37 Mbps | 3262ms |
| 延边卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 1.87 Mbps | 4091ms |
| 新疆卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.58 Mbps | 245ms |
| 江苏卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.32 Mbps | 5410ms |
| 江苏卫视4K | 卫视4K | 1 | 3840x2160p | H264  | 25 | 3.66 Mbps | 4029ms |
| 江西卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.35 Mbps | 3669ms |
| 河北卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 7.88 Mbps | 6169ms |
| 河北卫视4K | 卫视4K | 1 | 3840x2160p | H264  | 25 | 7.44 Mbps | 3381ms |
| 河南卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.29 Mbps | 3905ms |
| 浙江卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.77 Mbps | 703ms |
| 浙江卫视4K | 卫视4K | 1 | 3840x2160p | HEVC  | 50 | 7.4 Mbps | 2589ms |
| 海南卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.34 Mbps | 4008ms |
| 深圳卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.34 Mbps | 4198ms |
| 深圳卫视4K | 卫视4K | 1 | 3840x2160p | H264  | 25 | 5.69 Mbps | 4238ms |
| 湖北卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.26 Mbps | 4189ms |
| 湖南卫视 | 卫视 | 1 | 1920x1080p | HEVC  | 25 | 0.49 Mbps | 3631ms |
| 甘肃卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.02 Mbps | 322ms |
| 苏州4K | 卫视4K | 1 | 3840x2160p | H264  | 25 | 9.73 Mbps | 3835ms |
| 西藏卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.26 Mbps | 255ms |
| 贵州卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4 Mbps | 5226ms |
| 辽宁卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.47 Mbps | 638ms |
| 重庆卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.33 Mbps | 3267ms |
| 陕西卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.32 Mbps | 3381ms |
| 青海卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.2 Mbps | 210ms |
| 黑龙江卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.31 Mbps | 3292ms |

本轮缺少的常规频道：CCTV-16 4K

连接异常 420 条，HTTP 错误 51 条，清单或音视频无效 889 条，连续失败跳过 206 条。复核未通过 5 条。

## 订阅读取情况

- 成功 · https://raw.githubusercontent.com/Max4ev1r/iptv-subscription/main/tv.m3u
- 成功 · https://raw.githubusercontent.com/best-fan/iptv-sources/main/cn_cctv.m3u8
- 成功 · https://raw.githubusercontent.com/best-fan/iptv-sources/main/cn_province.m3u8
- 成功 · https://raw.githubusercontent.com/best-fan/iptv-sources/main/cn_pay.m3u8
- 成功 · https://raw.githubusercontent.com/best-fan/iptv-sources/main/cn_all.m3u8
- 成功 · https://raw.githubusercontent.com/vbskycn/iptv/master/tv/iptv4.m3u
- 成功 · https://raw.githubusercontent.com/CCSH/IPTV/refs/heads/main/others.txt
- 成功 · https://raw.githubusercontent.com/CCSH/IPTV/main/live_lite.m3u
- 成功 · https://raw.githubusercontent.com/Supprise0901/TVBox_live/main/live.txt
- 成功 · https://raw.githubusercontent.com/zilong7728/Collect-IPTV/main/best_sorted.m3u
- 成功 · https://raw.githubusercontent.com/akiralereal/iptv/main/IPTV.m3u
- 成功 · https://gitee.com/gly358617629/iptv/raw/master/IPTV.txt
- 成功 · https://raw.githubusercontent.com/jiandantv/IPTV2026/main/live_lite.m3u
- 成功 · https://raw.githubusercontent.com/iptv-org/iptv/master/streams/cn.m3u
- 成功 · https://myernestlu.github.io/zby.txt
