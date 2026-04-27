"""
多源数据融合特征计算引擎 (utils/feature_engine.py)
====================================================
核心学术实现：严格复现论文中的加权融合评分公式

论文公式:
  final_score = 0.3 * accessibility_score + 0.2 * season_score + 0.5 * popularity_score

三项特征定义:
  1. 交通便利度 (accessibility_score): 0~1, 出行时间越短/换乘越少得分越高
  2. 季节适配度 (season_score):      0~1, 动画场景季节与用户查询季节一致得分最高
  3. 跨平台人气分 (popularity_score): 0~1, 作品热度越高得分越高

权重可由Agent4动态调整，默认值遵循论文推荐配置。
"""

from datetime import datetime
from typing import Dict, Optional


# ==================== 季节映射表 ====================
# 用于计算季节适配度

SEASON_MONTHS = {
    "春": [3, 4, 5],
    "夏": [6, 7, 8],
    "秋": [9, 10, 11],
    "冬": [12, 1, 2],
}

# 用户关键词 → 标准季节
SEASON_ALIASES = {
    "春天": "春", "春季": "春", "3月": "春", "4月": "春", "5月": "春",
    "夏天": "夏", "夏季": "夏", "6月": "夏", "7月": "夏", "8月": "夏",
    "秋天": "秋", "秋季": "秋", "9月": "秋", "10月": "秋", "11月": "秋",
    "冬天": "冬", "冬季": "冬", "12月": "冬", "1月": "冬", "2月": "冬",
    "全年": "全年", "全年皆可": "全年",
}


def get_current_season() -> str:
    """根据当前月份返回季节名"""
    month = datetime.now().month
    for season, months in SEASON_MONTHS.items():
        if month in months:
            return season
    return "春"


# ==================== 特征1: 交通便利度 ====================

def calculate_accessibility(travel_time_min: int, transfer_count: int) -> float:
    """
    计算交通便利度得分 (0~1标准化)
    
    公式:
      raw = 1.0 - 0.6*(travel_time_min / 180) - 0.4*(transfer_count / 5)
      score = clamp(raw, 0.0, 1.0)
    
    参数:
      travel_time_min: 最近车站步行/车程分钟数
      transfer_count:  换乘次数
    
    学术依据:
      出行时间越短、换乘越少，巡礼便利性越高。
      出行时间权重0.6（主要因素），换乘次数权重0.4（次要因素）。
      180分钟为极限（如北海道偏远地区），5次为极限换乘。
    """
    time_factor = max(0.0, 1.0 - travel_time_min / 180.0)
    transfer_factor = max(0.0, 1.0 - transfer_count / 5.0)
    raw = 0.6 * time_factor + 0.4 * transfer_factor
    return round(max(0.0, min(1.0, raw)), 4)


# ==================== 特征2: 季节适配度 ====================

def calculate_season_similarity(location_season: str, query_season: str) -> float:
    """
    计算季节适配度得分 (0~1标准化)
    
    规则:
      - 完全匹配:         1.0  (如用户选"夏"且地点标注"夏")
      - "全年"匹配任意:    0.8  (如地点标注"全年")
      - 邻近季节:         0.5  (如用户选"春"但地点标注"夏")
      - 完全相反季节:     0.2  (如用户选"冬"但地点标注"夏")
      - 无季节信息:       0.5  (默认中等)
    
    参数:
      location_season: 地点标注的场景季节
      query_season:    用户查询/当前季节
    """
    if not location_season or location_season == "":
        return 0.5
    if location_season == "全年":
        return 0.8
    if query_season == "全年":
        return 0.8
    if location_season == query_season:
        return 1.0

    # 邻近季节检查
    season_order = ["春", "夏", "秋", "冬"]
    try:
        idx_loc = season_order.index(location_season)
        idx_qry = season_order.index(query_season)
        dist = min(abs(idx_loc - idx_qry), 4 - abs(idx_loc - idx_qry))
        if dist == 1:
            return 0.6
        elif dist == 2:
            return 0.3
    except ValueError:
        pass
    return 0.2


# ==================== 特征3: 跨平台人气分 ====================

def normalize_popularity(raw_popularity: float) -> float:
    """
    跨平台人气得分 (0~1标准化，已直接使用数据库中的归一化值)
    
    数据库中的 popularity_score 已经是0~1标准化的值：
      - 基于番组计划评分(fade)×anitabi地标数量×粉丝巡礼热度综合计算
      - 0.90+: 现象级IP（你的名字 0.95、灌篮高手 0.95、EVA 0.90）
      - 0.80~0.89: 高人气作品（京吹 0.80、未闻花名 0.82、轻音 0.88）
      - 0.70~0.79: 人气作品（冰菓 0.75、LLSS 0.75）
      - 0.50~0.69: 中等热度作品
      - 0.50以下: 相对冷门作品
    
    直接返回数据库值即可（已在seed_data中预设）。
    """
    return round(max(0.0, min(1.0, raw_popularity)), 4)


# ==================== 核心公式: 多源数据融合加权推荐 ====================

def calculate_final_score(
    accessibility: float,
    season: float,
    popularity: float,
    w_accessibility: float = 0.3,
    w_season: float = 0.2,
    w_popularity: float = 0.5,
) -> dict:
    """
    多源数据融合加权推荐算法的核心评分函数
    
    学术公式 (遵循论文 "Tourist Spot Recommendation for Anime
    Pilgrimage Considering Anime Features and Transportation
    Accessibility" 中的融合策略):
    
        final_score = w_a * A_score + w_s * S_score + w_p * P_score
        
        where:
          A_score = accessibility_score   ∈ [0, 1]  (交通便利度)
          S_score = season_score          ∈ [0, 1]  (季节适配度)
          P_score = popularity_score      ∈ [0, 1]  (跨平台人气)
          
          w_a = 0.3  (默认交通权重)
          w_s = 0.2  (默认季节权重)
          w_p = 0.5  (默认人气权重)
    
    参数:
      accessibility: 交通便利度 (0~1)
      season:        季节适配度 (0~1)
      popularity:    跨平台人气 (0~1)
      w_*:           动态权重（由Agent4反馈学习调整）
    
    返回:
      {
        "final_score": float,          # 综合得分 (0~1)
        "accessibility_contrib": float, # 交通贡献分
        "season_contrib": float,        # 季节贡献分
        "popularity_contrib": float,    # 人气贡献分
        "formula": str,                 # 公式可视化
        "reasoning": str,               # 推荐理由（可解释性）
      }
    """
    # 归一化权重（确保和为1.0）
    total_w = w_accessibility + w_season + w_popularity
    if total_w <= 0:
        total_w = 1.0
    wa = w_accessibility / total_w
    ws = w_season / total_w
    wp = w_popularity / total_w

    # 计算加权贡献
    contrib_a = round(wa * accessibility, 4)
    contrib_s = round(ws * season, 4)
    contrib_p = round(wp * popularity, 4)
    final = round(contrib_a + contrib_s + contrib_p, 4)

    # 生成公式可视化字符串
    formula = (
        f"final = {wa:.2f}×{accessibility:.2f} + "
        f"{ws:.2f}×{season:.2f} + "
        f"{wp:.2f}×{popularity:.2f} = {final:.4f}"
    )

    # 生成推荐理由（可解释性）
    reasoning_parts = []
    if contrib_p >= 0.4:
        reasoning_parts.append("人气极高，是巡礼必去的打卡圣地")
    elif contrib_p >= 0.25:
        reasoning_parts.append("作品热度较高，巡礼体验有保障")
    if contrib_a >= 0.2:
        reasoning_parts.append("交通非常便利，适合一日游")
    elif contrib_a >= 0.1:
        reasoning_parts.append("交通较为便利")
    else:
        reasoning_parts.append("位置稍偏远，建议预留充足时间")
    if season >= 0.8:
        reasoning_parts.append("当前季节与动画场景高度契合")
    elif season >= 0.5:
        reasoning_parts.append("季节适配度良好")

    return {
        "final_score": final,
        "accessibility_contrib": contrib_a,
        "season_contrib": contrib_s,
        "popularity_contrib": contrib_p,
        "formula": formula,
        "reasoning": "；".join(reasoning_parts) if reasoning_parts else "综合评分一般",
    }


def calculate_location_features(location: Dict, query_season: str = "") -> Dict:
    """
    为单个地点计算完整的特征得分和加权融合分数
    
    参数:
      location: 从数据库读取的地点记录（需包含学术特征字段）
      query_season: 用户查询的季节偏好
    
    返回:
      包含所有特征得分 + final_score + 推荐理由的字典
    """
    # 特征1: 交通便利度
    a_score = calculate_accessibility(
        location.get("travel_time_min", 60),
        location.get("transfer_count", 1)
    )

    # 特征2: 季节适配度
    loc_season = location.get("season_tag", "")
    if not query_season:
        query_season = get_current_season()
    s_score = calculate_season_similarity(loc_season, query_season)

    # 特征3: 跨平台人气
    p_score = normalize_popularity(location.get("popularity_score", 0.5))

    # 获取动态权重
    from database.db_manager import get_all_feature_weights
    weights = get_all_feature_weights()
    wa = weights.get("accessibility", 0.3)
    ws = weights.get("season", 0.2)
    wp = weights.get("popularity", 0.5)

    # 核心融合
    result = calculate_final_score(a_score, s_score, p_score, wa, ws, wp)

    return {
        "accessibility_score": a_score,
        "season_score": s_score,
        "popularity_score": p_score,
        "feature_weights": {"accessibility": wa, "season": ws, "popularity": wp},
        "final_score": result["final_score"],
        "accessibility_contrib": result["accessibility_contrib"],
        "season_contrib": result["season_contrib"],
        "popularity_contrib": result["popularity_contrib"],
        "formula": result["formula"],
        "reasoning": result["reasoning"],
    }
