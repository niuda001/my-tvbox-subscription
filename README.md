# 我的 TVBox 自动订阅

每天两次自动从公开上游实测直播源，只保留 **1080p 逐行** 和 **4K/8K** 两种画质列表，每频道 1 条当天最佳线路，生成后自动推送到 Gitee。

## TVBox 订阅地址（只需这两条）

**1080p（1920×1080 逐行）**
```
https://gitee.com/ss123true/my-tvbox-subscription/raw/main/output/1080p.m3u
```

**4K / 8K（≥3840×2160）**
```
https://gitee.com/ss123true/my-tvbox-subscription/raw/main/output/4k.m3u
```

EPG 节目单已内置在文件头（`https://epg.112114.xyz/eps.xml`），不用另外配置。

## 自动更新

- **云端（主力）**：Gitee Go 定时构建 `.workflow/UpdateSubscription.yml`，每天两次自动检测并提交，**电脑关机也会更新**。
  首次开通 Gitee Go 后，每个仓库有 200 分钟免费构建时长，账号每月还有 500 分钟免费额度。
- **本地备用**：Windows 任务计划 `TVBox订阅每日更新` 每天 06:00 / 18:00 执行 `update.bat`（仅开机时）。
- 若通过检测的频道不足 30 个，保留上次结果不覆盖。

## 手动运行

双击 `update.bat`，或在 Gitee Go 页面点「运行」。
