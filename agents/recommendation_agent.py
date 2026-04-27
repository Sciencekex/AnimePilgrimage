"""
Agent 3: 加权融合排序Agent——核心算法Agent (agents/recommendation_agent.py)
======================================================================
职责：
1. 接收Agent2输出的带特征得分的地点列表
2. 调用加权公式计算final_score（如尚未计算）
3. 按final_score降序输出Top-N推荐
4. 生成推荐理由（可解释性，学术加分项）

核心公式:
  final_score = w_a * A_score + w_s * S_score + w_p * P_score
  default:    0.3  * A       + 0.2  * S       + 0.5  * P

执行层：融合排序 + 可解释输出
"""

from typing import Dict, List
from utils.feature_engine import calculate_location_features
from database.db_manager import get_all_feature_weights


class RecommendationAgent:
    """加权融合排序Agent（核心算法）"""

    def __init__(self):
        self.agent_name = "加权融合排序Agent（Recommender·学术版）"

    def rank(self, locations: List[Dict], query_season: str = "") -> List[Dict]:
        """
        对地点列表进行加权融合排序
        
        如果地点尚未计算final_score（来自远程数据），重新计算。
        
        参数:
          locations: Agent2输出的特征地点列表
          query_season: 用户季节偏好
        """
        for loc in locations:
            if "final_score" not in loc or loc.get("_source") != "local":
                features = calculate_location_features(loc, query_season)
                loc.update(features)

        locations.sort(key=lambda x: x.get("final_score", 0), reverse=True)
        return locations

    def get_top_n(self, locations: List[Dict], n: int = 5) -> List[Dict]:
        """返回Top-N推荐"""
        ranked = self.rank(locations)
        return ranked[:n]

    def explain(self, location: Dict) -> str:
        """
        生成推荐理由（可解释性）
        
        格式:
          "final_score = w_a * A_score + w_s * S_score + w_p * P_score = 最终得分"
          附带：交通便利程度、季节匹配度、人气水平说明
        """
        if location.get("formula"):
            return location["formula"] + "\n" + location.get("reasoning", "")
        return "暂无详细评分信息"

    def generate_report(self, locations: List[Dict], structured_query: Dict) -> str:
        """
        生成完整的学术推荐报告
        
        包含：
          - 筛选条件回顾
          - 当前特征权重
          - Top-N推荐列表（含公式展开）
          - 综合推荐说明
        """
        ranked = self.rank(locations, structured_query.get("query_season", ""))
        weights = get_all_feature_weights()

        lines = []
        lines.append("=" * 60)
        lines.append("   动漫圣地巡礼 · 多源数据融合加权推荐报告")
        lines.append("   基于论文公式: final = 0.3A + 0.2S + 0.5P")
        lines.append("=" * 60)
        lines.append("")

        # 查询条件
        city = structured_query.get("city", "不限")
        anime = structured_query.get("anime", "不限")
        season = structured_query.get("query_season", "当前季节")
        lines.append(f"  查询条件: 城市={city} | 动漫={anime} | 季节={season}")
        lines.append(f"  当前权重: A={weights.get('accessibility',0.3):.2f} S={weights.get('season',0.2):.2f} P={weights.get('popularity',0.5):.2f}")
        lines.append("")

        # 推荐列表
        lines.append("  ── Top-N 推荐结果 ──")
        lines.append("")
        for i, loc in enumerate(ranked[:10]):
            name = loc.get("name_cn", loc.get("name", "?"))
            anime_n = loc.get("anime_name", "")
            final = loc.get("final_score", 0)
            a = loc.get("accessibility_score", 0)
            s = loc.get("season_score", 0)
            p = loc.get("popularity_score", 0)
            reasoning = loc.get("reasoning", "")

            rank_mark = "🏆" if i == 0 else "🥈" if i == 1 else "🥉" if i == 2 else f"#{i+1}"
            lines.append(f"  {rank_mark} {name} ({anime_n})")
            lines.append(f"     综合得分: {final:.4f}")
            lines.append(f"     A={a:.2f} | S={s:.2f} | P={p:.2f}")
            if reasoning:
                lines.append(f"     {reasoning}")
            lines.append("")

        lines.append("  📊 评分说明:")
        lines.append(f"     A=交通便利度({weights.get('accessibility',0.3):.0%})")
        lines.append(f"     S=季节适配度({weights.get('season',0.2):.0%})")
        lines.append(f"     P=跨平台人气({weights.get('popularity',0.5):.0%})")
        lines.append("")

        return "\n".join(lines)

    def generate_location_card(self, location: Dict) -> str:
        """生成单地点巡礼卡片"""
        name = location.get("name_cn", location.get("name", ""))
        anime = location.get("anime_name", "")
        city = location.get("city", "")
        final = location.get("final_score", 0)
        a = location.get("accessibility_score", 0)
        s = location.get("season_score", 0)
        p = location.get("popularity_score", 0)
        formula = location.get("formula", "")
        reasoning = location.get("reasoning", "")

        card = f"""
  ╔══════════════════════════════════════════════╗
  ║  🎌 学术评分卡 · {name}
  ╠══════════════════════════════════════════════╣
  ║  动漫: {anime} | 城市: {city}
  ║
  ║  ── 加权融合评分 ──
  ║  {formula}
  ║  综合得分: {final:.4f}
  ║  交通{self._bar(a)} {a:.2f}
  ║  季节{self._bar(s)} {s:.2f}
  ║  人气{self._bar(p)} {p:.2f}
  ║
  ║  {reasoning}
  ╚══════════════════════════════════════════════╝"""
        return card

    def _bar(self, val: float, width: int = 10) -> str:
        f = int(val * width)
        return "█" * f + "░" * (width - f)
