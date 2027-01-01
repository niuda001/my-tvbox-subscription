"""Legacy public-feed channel classifier copied from the old TVBox generator."""
from __future__ import annotations

import re

CCTV_NAMES = {
    1: "综合", 2: "财经", 3: "综艺", 4: "中文国际", 5: "体育", 6: "电影",
    7: "国防军事", 8: "电视剧", 9: "纪录", 10: "科教", 11: "戏曲",
    12: "社会与法", 13: "新闻", 14: "少儿", 15: "音乐", 16: "奥林匹克",
    17: "农业农村",
}

CCTV_MAIN_ORDER = [
    "CCTV-1 综合", "CCTV-2 财经", "CCTV-3 综艺", "CCTV-4 中文国际",
    "CCTV-5 体育", "CCTV-5+ 体育赛事", "CCTV-6 电影", "CCTV-7 国防军事",
    "CCTV-8 电视剧", "CCTV-9 纪录", "CCTV-10 科教", "CCTV-11 戏曲",
    "CCTV-12 社会与法", "CCTV-13 新闻", "CCTV-14 少儿", "CCTV-15 音乐",
    "CCTV-16 奥林匹克", "CCTV-17 农业农村", "CCTV-4K 超高清", "CCTV-8K 超高清",
]

CCTV_THEMATIC_ORDER = [
    "CCTV-4 欧洲", "CCTV-4 美洲", "CCTV-老故事", "CCTV-发现之旅",
    "CCTV-世界地理", "CCTV-卫生健康", "CCTV-中国天气", "CCTV-央视台球",
    "CCTV-风云足球", "CCTV-高尔夫网球", "CCTV-风云剧场", "CCTV-怀旧剧场",
    "CCTV-第一剧场", "CCTV-风云音乐", "CCTV-文化精品", "CCTV-女性时尚",
    "CCTV-电视指南", "CCTV-兵器科技", "CGTN", "CGTN 纪录", "CGTN 法语",
    "CGTN 西语", "CGTN 阿语", "CGTN 俄语",
]

SAT_ORDER = [
    "北京卫视", "天津卫视", "河北卫视", "山西卫视", "内蒙古卫视", "辽宁卫视",
    "吉林卫视", "黑龙江卫视", "东方卫视", "江苏卫视", "浙江卫视", "安徽卫视",
    "东南卫视", "海峡卫视", "江西卫视", "山东卫视", "山东教育卫视", "河南卫视",
    "湖北卫视", "湖南卫视", "广东卫视", "大湾区卫视", "广西卫视", "海南卫视",
    "重庆卫视", "四川卫视", "贵州卫视", "云南卫视", "西藏卫视", "陕西卫视",
    "甘肃卫视", "青海卫视", "宁夏卫视", "新疆卫视", "深圳卫视", "厦门卫视",
    "星空卫视", "兵团卫视", "农林卫视", "安多卫视", "三沙卫视", "延边卫视",
    "康巴卫视", "人间卫视",
]

OFFICIAL_HOSTS = {
    "ali-m-l.cztv.com", "bp-resource-dfl.bestv.cn", "hlsal-ldvt.qing.mgtv.com",
    "shangyan-livod-cdn.cmsrict.com", "event.pull.hebtv.com", "120.211.62.180",
    "idclive.hljtv.com", "live.vtibet.cn", "gc6b9g2jvpee.gzstv.com",
    "play1-qk.nmtv.cn", "live.zohi.tv", "live.fanmingming.cn", "live.fanmingming.com",
    "txmov2.a.kwimgs.com", "tylive.kan0512.com",
}

TOKEN_RE = re.compile(
    r"(?i)(wss?secret|wstime|livodtoken|auth_key|msisdn=|timestamp=|token=|txsecret|txtime|sign=|expires=)"
)

# Provider's multicast group has mostly local channels plus these thematic
# channels. These specific names belong to the "其他" menu.
PROVIDER_OTHER = {
    "24小时城市联赛轮播台", "CETV1", "CETV2", "CETV4", "中华特产", "书画频道",
    "体坛名栏汇", "和美乡途轮播台", "四海钓鱼", "建党105周年巡礼", "快乐垂钓",
    "新动力量创一流", "新片放映厅", "最强综艺趴", "武术世界", "环球旅游",
    "经典动画大集合", "经典香港电影", "财富天下", "赛事最经典", "CHC影迷电影",
}

VBSKY_LOCAL_FROM_MOVIE = {"东阳影视生活", "南宁影视娱乐", "浙江教科影视"}

JUNK_NAMES = {
    "支持作者", "更新时间", "免费分享", "接口软件永远免费", "长期维护切勿贩卖",
    "卡左右可换源", "网络收集随时失效", "协议软件永远免费",
}
JUNK_SUBSTR = ("刷新就是新内容", "刷屏就是新内容", "最新接口")

QUALITY_TAIL = re.compile(
    r"\s*[\(\[（【]\s*(?:360|480|540|576|720|1080|1440|2160|4K|8K|UHD|HD|SD|S|高清|标清|超清)"
    r"[^\)\]）】]*[\)\]）】]\s*$",
    re.I,
)


def clean_base(name):
    s = re.sub(r"\s+", " ", name).strip()
    s = QUALITY_TAIL.sub("", s).strip()
    # 旧 TVBox 列表会在台名后附加 [1920x1080p|H264|...] 之类的实测信息。
    s = re.sub(r"\s*\[[^\]]*\]\s*$", "", s).strip()
    s = re.sub(r"\s*[✔√]\s*原?\s*$", "", s).strip()
    return s


def cctv_display(name):
    s = clean_base(name).replace(" ", "")
    if not s.upper().startswith("CCTV"):
        return None
    s = s[4:]
    if s.startswith("-"):
        s = s[1:]
    su = s.upper()
    if su.startswith("4K"):
        return "CCTV-4K 超高清"
    if su.startswith("8K"):
        return None
    if su.startswith("5+") or su.startswith("5PLUS"):
        return "CCTV-5+ 体育赛事"
    m = re.match(r"^(\d{1,2})(.*)$", s)
    if m:
        num = int(m.group(1))
        rest = m.group(2)
        if 1 <= num <= 17:
            if num == 4 and "欧洲" in rest:
                return "CCTV-4 欧洲"
            if num == 4 and "美洲" in rest:
                return "CCTV-4 美洲"
            if rest.startswith("K"):
                return None
            return f"CCTV-{num} {CCTV_NAMES[num]}"
    thematic = [
        ("中国天气", "CCTV-中国天气"), ("卫生健康", "CCTV-卫生健康"),
        ("世界地理", "CCTV-世界地理"), ("央视台球", "CCTV-央视台球"),
        ("文化精品", "CCTV-文化精品"), ("女性时尚", "CCTV-女性时尚"),
        ("怀旧剧场", "CCTV-怀旧剧场"), ("电视指南", "CCTV-电视指南"),
        ("第一剧场", "CCTV-第一剧场"), ("老故事", "CCTV-老故事"),
        ("风云剧场", "CCTV-风云剧场"), ("风云足球", "CCTV-风云足球"),
        ("风云音乐", "CCTV-风云音乐"), ("高尔夫网球", "CCTV-高尔夫网球"),
        ("发现之旅", "CCTV-发现之旅"), ("兵器科技", "CCTV-兵器科技"),
    ]
    for key, display in thematic:
        if key in s:
            return display
    return None


def cgtn_display(name):
    s = clean_base(name).replace(" ", "")
    if not s.upper().startswith("CGTN"):
        return None
    rest = s[4:]
    if "纪录" in rest or "DOC" in rest.upper():
        return "CGTN 纪录"
    if "法" in rest:
        return "CGTN 法语"
    if "西" in rest or "西班牙" in rest:
        return "CGTN 西语"
    if "阿" in rest or "阿拉伯" in rest:
        return "CGTN 阿语"
    if "俄" in rest:
        return "CGTN 俄语"
    return "CGTN"


def satellite_display(name):
    s = clean_base(name)
    if "卫视" not in s:
        return None
    s = s[: s.index("卫视") + 2]
    if s == "福建海峡卫视":
        return "海峡卫视"
    if s == "中国农林卫视":
        return "农林卫视"
    if s == "南方卫视":
        return "大湾区卫视"
    return s


def host_of(url):
    try:
        return (urlparse(url).hostname or "").lower()
    except Exception:
        return ""


def classify(row):
    """Return (base_menu, display_name) or None."""
    src = row["source"]
    grp = row["group"]
    raw = row["name"]
    name = clean_base(raw)

    if not name:
        return None
    if name in JUNK_NAMES or any(x in name for x in JUNK_SUBSTR):
        return None
    if re.match(r"^\d{4}-\d{2}-\d{2}", name):
        return None

    if src == "iptvorg":
        if raw.strip() == "Guizhou TV (2160p)":
            return "卫视地方", "贵州卫视"
        return None
    if src == "lemon":
        # The Migu list currently returns HTTP 660 for every entry; if a future
        # refresh works it can be merged by dropping this guard.
        return None

    # The "CCTV-梨园" label in upstream lists actually points at Henan TV's
    # Liyuan channel (dxtx.hntv.tv/lypd). Keep it with the local channels.
    if "梨园" in name and (name.startswith("CCTV") or name in ("梨园", "梨园频道")):
        return "卫视地方", "河南·梨园频道"

    c = cctv_display(name)
    if c:
        return "央视频道", c
    g = cgtn_display(name)
    if g:
        return "央视频道", g
    if name in ("老故事", "发现之旅"):
        return "央视频道", "CCTV-" + name

    st = satellite_display(name)
    if st:
        return "卫视地方", st

    if src == "provider":
        if "影音剧场" in grp:
            return None
        if "河南地方" in grp:
            if name.startswith("河南"):
                return "卫视地方", name
            return "卫视地方", "河南·" + name
        if "电影在线" in grp:
            return "其他频道", name
        if "组播线路" in grp:
            if name == "梨园频道":
                return "卫视地方", "河南·梨园频道"
            if name in PROVIDER_OTHER or name.startswith("熊猫频道"):
                return "其他频道", name
            return "卫视地方", name
        if "IPV4线路" in grp:
            return "其他频道", name
        return "其他频道", name

    if src == "vbskycn":
        if name == "南国都市":
            return "卫视地方", name
        if "地方频道" in grp:
            if name.lower() == "苏州4k":
                return "卫视地方", "苏州4K"
            return "卫视地方", name
        if "卫视频道" in grp:
            if name.lower() == "苏州4k":
                return "卫视地方", "苏州4K"
            return "其他频道", name
        if "纪录频道" in grp:
            if "纪录" in name:
                return "其他频道", name
            return "卫视地方", name
        if "电影频道" in grp:
            if name in VBSKY_LOCAL_FROM_MOVIE:
                return "卫视地方", name
            return "其他频道", name
        if "儿童频道" in grp:
            if "少儿" in name:
                return "卫视地方", name
            return "其他频道", name
        if "数字频道" in grp:
            return "其他频道", name
        return "其他频道", name

    if src == "bestfan":
        return "其他频道", name

    # Unknown providers: keep visible rather than dropping.
    return "其他频道", name
