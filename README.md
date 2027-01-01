# 我的 TVBox 自动订阅

每天两次由 GitHub Actions 从公开上游实测直播源，只保留 **1080p 逐行** 和 **4K/8K** 两种画质列表，每频道 1 条当天最佳线路，生成后自动提交到 GitHub。

## TVBox 订阅地址（只需这两条）

**1080p（1920×1080 逐行）**
```
https://raw.githubusercontent.com/niuda001/my-tvbox-subscription/main/output/1080p.m3u
```

**4K / 8K（≥3840×2160）**
```
https://raw.githubusercontent.com/niuda001/my-tvbox-subscription/main/output/4k.m3u
```

如果直连 GitHub 打不开，可换用下面的加速地址（内容相同）：

**jsDelivr 加速（更新可能有几分钟缓存延迟）**
```
https://cdn.jsdelivr.net/gh/niuda001/my-tvbox-subscription@main/output/1080p.m3u
https://cdn.jsdelivr.net/gh/niuda001/my-tvbox-subscription@main/output/4k.m3u
```

**gh-proxy 加速（第三方，备用）**
```
https://gh-proxy.com/https://raw.githubusercontent.com/niuda001/my-tvbox-subscription/main/output/1080p.m3u
https://gh-proxy.com/https://raw.githubusercontent.com/niuda001/my-tvbox-subscription/main/output/4k.m3u
```

EPG 节目单已内置在文件头（`https://epg.112114.xyz/eps.xml`），不用另外配置。

## 自动更新

- **云端**：GitHub Actions 工作流 `.github/workflows/update-subscription.yml`，每天北京时间 **06:00、18:00** 自动构建并提交，**电脑关机也会更新**。
- 构建前会过滤已确认的错台、付费占位页和畸形地址，并优先使用已复核的正确线路。
- 若通过检测的频道不足 30 个，保留上次结果不覆盖。

## 手动运行

在 GitHub 仓库的 **Actions → Update TVBox subscription → Run workflow** 手动触发。
