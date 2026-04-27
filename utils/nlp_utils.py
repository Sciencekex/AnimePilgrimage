"""
简易NLP工具模块 (utils/nlp_utils.py)
=====================================
提供：
1. 中文关键词词典（城市、动漫IP、偏好标签等）
2. 关键词提取函数
3. 模糊匹配工具

设计思想：纯本地规则化NLP，不依赖任何外部API或深度学习框架，
通过预定义关键词词典 + 字符串匹配实现需求解析
"""

# ==================== 城市关键词词典 ====================
CITY_KEYWORDS = {
    "东京": ["东京", "新宿", "涉谷", "秋叶原", "下北泽", "信浓町", "代代木"],
    "京都": ["京都", "宇治", "出町柳", "修学院"],
    "镰仓": ["镰仓", "湘南", "江之岛", "七里滨", "由比滨"],
    "箱根": ["箱根", "芦之湖", "第三新东京"],
    "岐阜": ["岐阜", "飞驒", "高山", "飞驒古川"],
    "长野": ["长野", "诹访", "诹访湖", "糸守"],
    "札幌": ["札幌", "北海道"],
    "人吉": ["人吉", "熊本", "九州"],
    "秩父": ["秩父", "埼玉"],
    "金泽": ["金泽", "汤涌"],
    "名古屋": ["名古屋", "中部"],
    "千叶": ["千叶", "稻毛"],
    "馆林": ["馆林", "群马"],
    "那霸": ["那霸", "冲绳"],
    "沼津": ["沼津", "静冈", "内浦"],
    "滋贺": ["滋贺", "丰乡"],
    "富士": ["富士", "河口湖", "本栖湖", "身延"],
}

# ==================== 动漫IP关键词词典 ====================
ANIME_KEYWORDS = {
    "你的名字": ["你的名字", "君の名", "君名", "新海诚", "泷", "三叶"],
    "孤独摇滚": ["孤独摇滚", "波奇", "结束乐队", "下北泽", "ぼっち", "Bocchi"],
    "命运石之门": ["命运石之门", "石头门", "Steins Gate", "冈部", "助手", "克里斯蒂娜"],
    "秒速五厘米": ["秒速五厘米", "秒五", "秒5", "秒速"],
    "言叶之庭": ["言叶之庭", "言の葉の庭", "秋月", "雪野"],
    "吹响吧上低音号": ["吹响吧", "上低音号", "京吹", "久美子", "丽奈", "響け", "EUPHONIUM"],
    "玉子爱情故事": ["玉子", "玉子市场", "玉子爱情", "兔山", "饼藏", "出町柳"],
    "轻音少女": ["轻音", "K-ON", "轻音少女", "秋山澪", "平泽唯", "中野梓", "丰乡"],
    "冰菓": ["冰菓", "冰果", "古典部", "折木", "千反田", "奉太郎"],
    "灌篮高手": ["灌篮高手", "灌篮", "SLAM DUNK", "樱木", "流川", "晴子", "湘北"],
    "青春猪头少年": ["青春猪头", "青ブタ", "麻衣", "咲太", "兔女郎"],
    "新世纪福音战士": ["EVA", "福音战士", "新世纪福音", "EVA", "初号机", "碇真嗣"],
    "白色相簿2": ["白色相簿", "WHITE ALBUM", "WA2", "白学"],
    "夏目友人帐": ["夏目", "友人帐", "猫咪老师", "斑", "人吉"],
    "未闻花名": ["未闻花名", "花名", "面码", "仁太", "超和平Busters", "あの花"],
    "花开伊吕波": ["花开伊吕波", "花开", "伊吕波", "绪花", "喜翠庄"],
    "CLANNAD": ["CLANNAD", "CLANNAD", "朋也", "渚", "光坂"],
    "我的青春恋爱物语": ["春物", "大老师", "比企谷", "雪之下", "果青", "俺ガイル"],
    "比宇宙更远的地方": ["比宇宙更远", "小南极", "南极", "玉木", "报濑"],
    "LoveLive Sunshine": ["LLSS", "SUNSHINE", "Aqours", "LL", "Lovelive"],
    "摇曳露营": ["摇曳露营", "露营", "ゆるキャン", "凛", "抚子"],
}

# ==================== 偏好标签关键词词典 ====================
PREFERENCE_KEYWORDS = {
    "photo_spot": ["拍照", "打卡", "出片", "摄影", "好看", "拍照圣地", "拍照好看"],
    "quiet_spot": ["小众", "冷门", "人少", "清净", "安静", "不热门", "秘境", "少人"],
    "crowd_level_low": ["人少", "人不多", "不挤", "冷门", "避开人群", "清净"],
    "crowd_level_high": ["热闹", "人多", "主流", "经典"],
    "budget_low": ["便宜", "省钱", "低成本", "穷游", "不花钱", "免费"],
    "budget_high": ["高档", "不差钱", "豪华"],
    "short_trip": ["短途", "一天", "当日", "半日", "半天", "一日游"],
}

# ==================== 时间关键词 ====================
TIME_KEYWORDS = {
    "春季": ["春天", "春季", "樱花", "3月", "4月", "三月", "四月"],
    "夏季": ["夏天", "夏季", "暑假", "6月", "7月", "8月", "六月", "七月", "八月"],
    "秋季": ["秋天", "秋季", "红叶", "9月", "10月", "11月", "九月", "十月", "十一月"],
    "冬季": ["冬天", "冬季", "下雪", "雪景", "12月", "1月", "2月", "十二月", "一月", "二月"],
}


def extract_keywords(text: str, keyword_dict: dict) -> list:
    """
    从输入文本中提取关键词
    输入：用户原始文本 + 关键词词典
    输出：匹配到的关键词列表（按匹配长度降序，优先长词匹配）
    """
    matched = []
    text_lower = text.lower()
    for key, keywords in keyword_dict.items():
        for kw in keywords:
            if kw.lower() in text_lower:
                matched.append((key, kw, len(kw)))
    # 按匹配长度降序排序（长词优先），去重保留key
    matched.sort(key=lambda x: x[2], reverse=True)
    seen = set()
    result = []
    for key, kw, _ in matched:
        if key not in seen:
            seen.add(key)
            result.append(key)
    return result


def extract_city(text: str) -> str:
    """从文本中提取目标城市，返回城市名或空字符串"""
    cities = extract_keywords(text, CITY_KEYWORDS)
    return cities[0] if cities else ""


def extract_anime(text: str) -> str:
    """从文本中提取动漫IP名称，返回动漫名或空字符串"""
    animes = extract_keywords(text, ANIME_KEYWORDS)
    return animes[0] if animes else ""


def extract_preferences(text: str) -> dict:
    """
    从文本中提取用户偏好标签
    返回：偏好字典 {preference_type: bool/str}
    """
    prefs = {}
    for pref_type, keywords in PREFERENCE_KEYWORDS.items():
        for kw in keywords:
            if kw in text:
                if pref_type == "photo_spot":
                    prefs["photo_spot"] = True
                elif pref_type == "quiet_spot":
                    prefs["quiet_spot"] = True
                elif pref_type == "crowd_level_low":
                    prefs["crowd_level"] = "少"
                elif pref_type == "crowd_level_high":
                    prefs["crowd_level"] = "多"
                elif pref_type == "budget_low":
                    prefs["budget_level"] = "低"
                elif pref_type == "budget_high":
                    prefs["budget_level"] = "高"
                elif pref_type == "short_trip":
                    prefs["short_trip"] = True
                break
    return prefs


def extract_time(text: str) -> str:
    """从文本中提取出行时间倾向，返回季节名或空字符串"""
    times = extract_keywords(text, TIME_KEYWORDS)
    return times[0] if times else ""


def is_vague_input(text: str) -> bool:
    """
    判断用户输入是否过于模糊
    """
    text_stripped = text.strip()
    if len(text_stripped) < 3:
        return True
    vague_patterns = ["推荐", "帮我", "想去", "巡礼", "有没有", "哪里好", "推荐一下"]
    if any(p in text_stripped for p in vague_patterns) and len(text_stripped) <= 6:
        return True
    return False


def get_missing_conditions(text: str) -> list:
    """
    检查用户输入中还缺少哪些关键条件
    返回：缺失条件列表（中文描述）
    """
    missing = []
    city = extract_city(text)
    anime = extract_anime(text)
    prefs = extract_preferences(text)

    if not city and not anime:
        missing.append("您想去哪个城市？或者想看哪部动漫的圣地？")
    elif not city:
        missing.append("您想去哪个城市巡礼呢？（例如：东京、京都、镰仓...）")
    elif not anime:
        missing.append("您想看哪部动漫的圣地呢？（例如：你的名字、灌篮高手...）")

    if not prefs:
        missing.append("您有什么偏好吗？（例如：喜欢拍照打卡 / 想去人少冷门的地方 / 偏好低成本穷游...）")

    return missing
