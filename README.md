# 我的 TVBox / APTV 订阅（Gitee 国内构建）

由 **Gitee Go 国内构建机** 执行测速并生成订阅：从公开上游抓取直播源，保留 **1080p 逐行** 和 **4K/8K** 两种画质，同时生成 TVBox 与 APTV 列表，每频道只保留 1 条最佳线路。

Gitee Go 流水线**没有配置定时或推送自动执行**，只在手动点击“运行”时更新；测速由国内构建机直连完成，结果更接近电视实际播放体验。

已接入 [Max4ev1r/iptv-subscription](https://github.com/Max4ev1r/iptv-subscription) 每日实测的国内快源作为优先候选；线路仍需通过本项目的解码、连续分片和坏源过滤，未通过时自动回退到原有上游。

## TVBox 订阅地址（合并版，推荐只添加这 1 条）

一个地址同时包含主流程的央视、卫视、4K/8K 频道，以及补充频道；每频道只保留 1 条。所有候选都在 Gitee 国内构建机中重新抓取、解码、连续分片复核，未通过验证的不会沿用旧线路。选源优先使用 Max4ev1r 等国内快源；在电视上实测卡顿的 4K 频道（CCTV-4K、河北卫视4K、广东卫视4K）直接过滤。

**Gitee 国内直连（推荐）**
```
https://gitee.com/ss123true/my-tvbox-subscription/raw/main/output/tvbox.m3u
```

**GitHub 备用（gh-proxy 加速）**
```
https://gh-proxy.com/https://raw.githubusercontent.com/niuda001/my-tvbox-subscription/main/output/tvbox.m3u
```

最新 Gitee 构建通过验证 **127 个频道**（4K专区 5、央视频道 25、卫视地方 93、其他频道 4），数量会随线路状态变化。主流程本次产出 1080p 58 条、4K/8K 4 条，APTV 列表 62 条，补充频道 65 条；合并后 TVBox 列表共 127 个频道。

只要单一画质时，可使用：
- 只要 1080p：`https://gitee.com/ss123true/my-tvbox-subscription/raw/main/output/1080p.m3u`
- 只要 4K / 8K：`https://gitee.com/ss123true/my-tvbox-subscription/raw/main/output/4k.m3u`

合并版 `tvbox.m3u` 沿用原电视列表格式，EPG 在 TVBox 设置中单独配置；单独的 `1080p.m3u`、`4k.m3u` 文件头仍内置 EPG。

## APTV 订阅地址

APTV 专用列表包含主流程全部合格的 1080p 与 4K/8K 频道，使用干净的频道名、频道分组、台标，以及已适配的 APTV 频道 ID 和官方 EPG。

**Gitee 国内直连（推荐）**
```
https://gitee.com/ss123true/my-tvbox-subscription/raw/main/output/aptv.m3u
```

**GitHub 备用（gh-proxy 加速）**
```
https://gh-proxy.com/https://raw.githubusercontent.com/niuda001/my-tvbox-subscription/main/output/aptv.m3u
```

在 APTV 中打开：**配置中心 → 右上角加号 → 订阅配置**，粘贴上面的链接并开启自动刷新即可。

## 更新说明

- **Gitee Go 手动流水线（当前主用）**：`.workflow/UpdateSubscription.yml`，流水线名称为“TVBox 订阅手动构建”。在 Gitee 仓库页面进入 **流水线 → TVBox 订阅手动构建 → 运行**，确认后即可在国内构建机上完成抓取、解码、复核、测速、生成并自动提交回 Gitee。流水线不配置 `triggers`，不会定时执行。构建约 5～6 分钟；生产变量保存在 Gitee Go 的“通用变量”中（`PUSH_USER`、`PUSH_PASS`，其中 `PUSH_PASS` 为密文）。本次使用的 Python 3.12 由流水线在自定义构建环境中安装。
- **GitHub Actions（仅保留手动备用）**：`.github/workflows/update-subscription.yml` 已移除 `schedule`，只保留 `workflow_dispatch`。GitHub 构建机在海外，其测速结果不适合作为国内源的硬性门槛，因此不再自动运行。
- **本机定时任务已停用**：Windows 计划任务 `TVBox GitHub Actions 自动触发` 已禁用，不再在 07:05、19:05 触发 GitHub 构建。
- **卡顿频道过滤**：在电视上实测卡顿的 4K 频道（当前为 `CCTV-4K`、`河北卫视4K`、`广东卫视4K`）无论测速结果如何都不发布，补充频道同样屏蔽。测速只做坏源过滤，不把海外构建机的速度当作国内源的统一硬性门槛，仍以国内快源优先的选源逻辑为准。
- **频道来源**：原有的 `live-hd.m3u` 是本地脚本从多个公开上游抓取、实测后合并出来的，不是单一上游。主要来源是 Supprise0901/TVBox_live、best-fan/iptv-sources、vbskycn/iptv、iptv-org/iptv、zxb7500644/tv-source 等。Gitee Go 每次都会重新拉取这些上游，并把 `seed/extra_channels.m3u` 作为补充频道目录和候选线路；所有候选重新解码、连续分片复核并测速，只发布通过验证的线路。
- **优先快源**：Max4ev1r 每日实测的线路优先参与选择，通过本项目的直播校验后优先使用；失效或校验失败时自动回退到原有上游。
- 构建前会过滤已确认的错台、付费占位页和畸形地址。
- 若通过检测的频道不足 30 个，保留上次结果不覆盖。

## 手动运行

- **Gitee（主用）**：Gitee 仓库 `ss123true/my-tvbox-subscription` → **流水线** → **TVBox 订阅手动构建** → **运行** → 确认。
- **GitHub（备用）**：GitHub 仓库 **Actions → Update TVBox subscription → Run workflow** 手动触发。
