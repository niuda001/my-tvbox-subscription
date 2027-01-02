# 我的 TVBox / APTV 自动订阅

每天两次由 GitHub Actions 从公开上游实测直播源，保留 **1080p 逐行** 和 **4K/8K** 两种画质，并同时生成 TVBox 与 APTV 订阅列表，每频道 1 条当天最佳线路，生成后自动提交到 GitHub。

已接入 [Max4ev1r/iptv-subscription](https://github.com/Max4ev1r/iptv-subscription) 每日实测的国内快源作为优先候选；线路仍需通过本项目的解码、连续分片和坏源过滤，未通过时自动回退到原有上游。

## TVBox 订阅地址（合并版，推荐只添加这 1 条）

一个地址同时包含主流程的央视、卫视、4K/8K 频道，以及原有电视列表覆盖的地方和专题频道；每频道只保留 1 条。所有候选都在 GitHub Actions 中重新抓取、解码、连续分片复核，未通过验证的不会沿用旧线路。选源优先使用 Max4ev1r 等国内快源；在电视上实测卡顿的 4K 频道（CCTV-4K、河北卫视4K、广东卫视4K）直接过滤。最新构建通过验证 **121 个频道**（4K专区 4、央视频道 39、卫视地方 73、其他频道 5），数量会随线路状态每日变化。

**gh-proxy 加速（国内推荐）**
```
https://gh-proxy.com/https://raw.githubusercontent.com/niuda001/my-tvbox-subscription/main/output/tvbox.m3u
```

**GitHub 直连**
```
https://raw.githubusercontent.com/niuda001/my-tvbox-subscription/main/output/tvbox.m3u
```

只要单一画质时，仍可使用原来的两条列表（GitHub 直连）：
- 只要 1080p：`https://raw.githubusercontent.com/niuda001/my-tvbox-subscription/main/output/1080p.m3u`
- 只要 4K / 8K：`https://raw.githubusercontent.com/niuda001/my-tvbox-subscription/main/output/4k.m3u`

合并版 `tvbox.m3u` 沿用原电视列表格式，EPG 在 TVBox 设置中单独配置；单独的 `1080p.m3u`、`4k.m3u` 文件头仍内置 EPG。

## APTV 订阅地址

APTV 专用列表同样合并了全部合格的 1080p 与 4K/8K 频道，使用干净的频道名、频道分组、台标，以及已适配的 APTV 频道 ID 和官方 EPG。

**gh-proxy 加速（国内推荐）**
```
https://gh-proxy.com/https://raw.githubusercontent.com/niuda001/my-tvbox-subscription/main/output/aptv.m3u
```

**GitHub 直连**
```
https://raw.githubusercontent.com/niuda001/my-tvbox-subscription/main/output/aptv.m3u
```

在 APTV 中打开：**配置中心 → 右上角加号 → 订阅配置**，粘贴上面的链接并开启自动刷新即可。

## 自动更新

- **云端**：GitHub Actions 工作流 `.github/workflows/update-subscription.yml`，每天北京时间 **07:05、19:05** 构建并提交（生成 `1080p.m3u`、`4k.m3u`、`extras.m3u`、`tvbox.m3u`、`aptv.m3u` 和报告；时间安排在 Max4ev1r 约 06:27、18:27 更新之后）。由于 GitHub 该账号的云端 `schedule` 定时调度不可靠，现由本机 Windows 计划任务 `TVBox GitHub Actions 自动触发` 在 07:05、19:05 调用 GitHub API 启动云端构建；电脑开机时若错过时间会自动补触发，电脑关机期间不会触发（工作流内仍保留云端 cron 作为备用）。
- **卡顿频道过滤**：在电视上实测卡顿的 4K 频道（当前为 `CCTV-4K`、`河北卫视4K`、`广东卫视4K`）无论云端测速结果如何都不发布，补充频道同样屏蔽。注意：GitHub 构建机在海外，其测速结果不适合作为国内源的硬性门槛（会把国内快源误换为海外中转源），因此不使用全球统一的速度淘汰规则，仍以国内快源优先的选源逻辑为准。
- **频道来源**：原有的 `live-hd.m3u` 是本地脚本从多个公开上游抓取、实测后合并出来的，不是单一上游。主要来源是 Supprise0901/TVBox_live、best-fan/iptv-sources、vbskycn/iptv、iptv-org/iptv、zxb7500644/tv-source 等。现在 GitHub Actions 每次都会重新拉取这些上游，并把 `seed/extra_channels.m3u` 作为补充频道目录和候选线路；所有候选重新解码、连续分片复核并测速，只发布通过验证的线路。
- **优先快源**：Max4ev1r 每日实测的线路优先参与选择，通过本项目的直播校验后优先使用；失效或校验失败时自动回退到原有上游。
- 构建前会过滤已确认的错台、付费占位页和畸形地址。
- 若通过检测的频道不足 30 个，保留上次结果不覆盖。

## 手动运行

在 GitHub 仓库的 **Actions → Update TVBox subscription → Run workflow** 手动触发。
