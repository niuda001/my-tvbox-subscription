# 我的 TVBox 自动订阅

每天两次自动从公开上游实测直播源，每频道只保留 1 条当天最快最稳的线路，生成 `output/best.m3u` 并推送到 Gitee。TVBox 订阅 Gitee 的 raw 地址即可自动更新。

## TVBox 订阅地址（创建 Gitee 仓库后填入）

```
https://gitee.com/<你的用户名>/<仓库名>/raw/main/output/best.m3u
```

仅 1080p 以上：

```
https://gitee.com/<你的用户名>/<仓库名>/raw/main/output/1080p.m3u
https://gitee.com/<你的用户名>/<仓库名>/raw/main/output/4k.m3u
```

## 自动更新

Windows 任务计划程序已注册 `TVBox订阅每日更新`，每天 06:00 和 18:00 执行 `update.bat`：
1. `build.py --per 1` 拉取上游、解码实测、复核直播、每频道选 1 条；
2. 若通过频道 < 30，保留上次结果不发布；
3. 有变更才 `git commit` 并 `git push origin main`。

## 手动运行

双击 `update.bat`，或：
```
powershell -ExecutionPolicy Bypass -File .\setup-schedule.ps1
```
