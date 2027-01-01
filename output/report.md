# 构建报告

2027-01-01 10:31 UTC ｜ 上游 15/15 ｜ 去重候选 2743 ｜ 解出音视频 1066 ｜ 复核 73 ｜ 保留 67 条 ｜ 频道 67 个

## 超高清实测

标有“缓冲风险”的线路在本次构建网络中分片采样下载速率低于分片码率，其他地区可能不同。

- CCTV-4K [3840x2160p|HEVC|50fps|10bit|HLG|33.18Mbps|6261ms|缓冲风险]
- 广东卫视4K [3840x2160p|HEVC|50fps|10bit|HLG|36.96Mbps|6236ms|缓冲风险]
- 江苏卫视4K [3840x2160p|H264|25fps|7.03Mbps|8967ms]
- 河北卫视4K [3840x2160p|H264|25fps|7.5Mbps|5690ms]
- 浙江卫视4K [3840x2160p|HEVC|50fps|7.42Mbps|3169ms]
- 深圳卫视4K [3840x2160p|H264|25fps|5.69Mbps|4826ms]
- 苏州4K [3840x2160p|H264|25fps|8.36Mbps|9750ms]

## 各频道首选线路

以下各列来自同一条首选线路。耗时包含清单读取、分片采样和解码，码率按整段长度估算。检测结果只代表本次构建网络，不保证各地区都能播放。

| 频道 | 分组 | 保留源 | 分辨率 | 编码 | 帧率 | 分片码率 | 耗时 |
|---|---|---:|---|---|---:|---:|---:|
| CCTV-1 | 央视 | 1 | 1920x1080p | H264  | 25 | 9.08 Mbps | 4348ms |
| CCTV-2 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.54 Mbps | 7545ms |
| CCTV-3 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.32 Mbps | 5226ms |
| CCTV-4 | 央视 | 1 | 1920x1080p | H264  | 25 | 10.4 Mbps | 8607ms |
| CCTV-5 | 央视 | 1 | 1920x1080p | H264  | 25 | 9.38 Mbps | 3931ms |
| CCTV-5+ | 央视 | 1 | 1920x1080i | H264  | 25 | 10.01 Mbps | 2689ms |
| CCTV-6 | 央视 | 1 | 1920x1080p | H264  | 25 | 9.1 Mbps | 7471ms |
| CCTV-7 | 央视 | 1 | 1920x1080p | H264  | 25 | 8.05 Mbps | 3216ms |
| CCTV-8 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.31 Mbps | 6109ms |
| CCTV-9 | 央视 | 1 | 1920x1080p | H264  | 25 | 4.34 Mbps | 6311ms |
| CCTV-10 | 央视 | 1 | 1920x1080p | H264  | 25 | 4.43 Mbps | 5540ms |
| CCTV-11 | 央视 | 1 | 1920x1080p | H264  | 25 | 4.39 Mbps | 5863ms |
| CCTV-12 | 央视 | 1 | 1920x1080p | H264  | 25 | 4.33 Mbps | 6378ms |
| CCTV-13 | 央视 | 1 | 1920x1080p | H264  | 25 | 10.49 Mbps | 4584ms |
| CCTV-14 | 央视 | 1 | 1920x1080p | H264  | 25 | 9.42 Mbps | 3714ms |
| CCTV-15 | 央视 | 1 | 1920x1080p | H264  | 25 | 3.99 Mbps | 5195ms |
| CCTV-16 | 央视 | 1 | 1920x1080p | H264  | 25 | 10.21 Mbps | 4416ms |
| CCTV-17 | 央视 | 1 | 1920x1080p | H264  | 25 | 9.39 Mbps | 8118ms |
| CCTV-4K | 央视4K | 1 | 3840x2160p | HEVC HLG | 50 | 33.18 Mbps | 6261ms |
| CCTV-8K | 央视 | 1 | 1920x1080p | H264  | 25 | 4.16 Mbps | 2137ms |
| CGTN | 央视 | 1 | 1920x1080p | H264  | 25 | 4.08 Mbps | 1369ms |
| CGTN 纪录 | 央视 | 1 | 1920x1080p | H264  | 30 | 5.22 Mbps | 2338ms |
| 三沙卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.16 Mbps | 2088ms |
| 东南卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.36 Mbps | 4734ms |
| 东方卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.32 Mbps | 8559ms |
| 中国教育1 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.36 Mbps | 8015ms |
| 云南卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.36 Mbps | 11404ms |
| 兵团卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.6 Mbps | 2133ms |
| 内蒙古卫视 | 卫视 | 1 | 720x576p | H264  | 25 | 3.28 Mbps | 2803ms |
| 北京卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.44 Mbps | 1874ms |
| 南国都市4K | 卫视 | 1 | 1920x1080p | H264  | 50 | 4.28 Mbps | 7071ms |
| 厦门卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 2.06 Mbps | 3970ms |
| 吉林卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.25 Mbps | 5617ms |
| 四川卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.36 Mbps | 9134ms |
| 大湾区卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.29 Mbps | 1693ms |
| 天津卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.2 Mbps | 951ms |
| 宁夏卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.58 Mbps | 2126ms |
| 安徽卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.36 Mbps | 5889ms |
| 山东卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.32 Mbps | 9224ms |
| 山西卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.63 Mbps | 3121ms |
| 广东卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.23 Mbps | 8862ms |
| 广东卫视4K | 卫视4K | 1 | 3840x2160p | HEVC HLG | 50 | 36.96 Mbps | 6236ms |
| 广西卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.4 Mbps | 7336ms |
| 延边卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 1.87 Mbps | 5243ms |
| 新疆卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.59 Mbps | 1556ms |
| 江苏卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.3 Mbps | 8664ms |
| 江苏卫视4K | 卫视4K | 1 | 3840x2160p | H264  | 25 | 7.03 Mbps | 8967ms |
| 江西卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.36 Mbps | 7266ms |
| 河北卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 7.64 Mbps | 4825ms |
| 河北卫视4K | 卫视4K | 1 | 3840x2160p | H264  | 25 | 7.5 Mbps | 5690ms |
| 河南卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.36 Mbps | 5981ms |
| 浙江卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.89 Mbps | 1524ms |
| 浙江卫视4K | 卫视4K | 1 | 3840x2160p | HEVC  | 50 | 7.42 Mbps | 3169ms |
| 海南卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.36 Mbps | 6332ms |
| 深圳卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 6.91 Mbps | 3024ms |
| 深圳卫视4K | 卫视4K | 1 | 3840x2160p | H264  | 25 | 5.69 Mbps | 4826ms |
| 湖北卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.65 Mbps | 9013ms |
| 湖南卫视 | 卫视 | 1 | 1920x1080p | HEVC  | 25 | 0.49 Mbps | 2882ms |
| 甘肃卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.82 Mbps | 1263ms |
| 苏州4K | 卫视4K | 1 | 3840x2160p | H264  | 25 | 8.36 Mbps | 9750ms |
| 西藏卫视 | 卫视 | 1 | 1920x1080i | H264  | 25 | 10.16 Mbps | 2552ms |
| 贵州卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.36 Mbps | 9528ms |
| 辽宁卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.69 Mbps | 1137ms |
| 重庆卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.3 Mbps | 6594ms |
| 陕西卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 4.37 Mbps | 5487ms |
| 青海卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.54 Mbps | 1207ms |
| 黑龙江卫视 | 卫视 | 1 | 1920x1080p | H264  | 25 | 3.32 Mbps | 5469ms |

本轮缺少的常规频道：CCTV-16 4K

连接异常 520 条，HTTP 错误 56 条，清单或音视频无效 878 条，连续失败跳过 223 条。复核未通过 6 条。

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
