"""
Agent 2: 圣地数据匹配检索Agent (agents/matching_agent.py)
===========================================================
职责：
1. 接收NLU Agent解析后的结构化需求
2. 对接本地SQLite动漫圣地数据库
3. 多条件筛选 + 权重排序
4. 综合用户偏好（来自Feedback Agent的权重调整）
5. 输出匹配度由高到低的巡礼地点列表

设计思想：
- 基础匹配：SQL查询条件筛选
- 权重增强：综合基础权重 + 用户历史偏好权重 + 标签匹配加分
- 体现Agent「决策」能力——在多个候选中计算最优匹配
"""

from typing import Dict, List, Optional
from database.db_manager import (
    query_locations, get_preference_weight,
    get_liked_location_ids, get_all_anime_names, get_all_cities, get_all_regions
)


class MatchingAgent:
    """
    圣地数据匹配检索Agent
    =======================
    决策层：从数据库中筛选并排序最匹配的巡礼地点
    
    排序算法：
    总分 = 基础权重 + 条件匹配加分 + 用户偏好加成
    """

    def __init__(self):
        self.agent_name = "数据匹配Agent（Matcher）"

    def search(self, structured_query: Dict, limit: int = 10) -> List[Dict]:
        """
        根据结构化需求查询匹配的圣地地点
        
        参数：
            structured_query: NLU Agent输出的结构化需求字典
            limit: 返回结果数量上限
        
        返回：
            排序后的地点列表（匹配度从高到低）
        """
        city = structured_query.get("city", "")
        anime_name = structured_query.get("anime", "")
        preferences = structured_query.get("preferences", {})
        time_info = structured_query.get("time", "")

        # ---- 第一阶段：数据库条件查询 ----
        # 构建查询条件（逐步放宽以提高召回率）
        results = self._multi_pass_query(city, anime_name, preferences, limit)

        # ---- 第二阶段：计算综合匹配分数 ----
        scored_results = []
        for location in results:
            score = self._calculate_score(location, city, anime_name, preferences, time_info)
            location["match_score"] = round(score, 2)
            scored_results.append(location)

        # ---- 第三阶段：排序输出 ----
        scored_results.sort(key=lambda x: x["match_score"], reverse=True)

        # 添加匹配等级标注
        for r in scored_results:
            r["match_level"] = self._get_match_level(r["match_score"])

        return scored_results[:limit]

    def _multi_pass_query(self, city: str, anime_name: str, preferences: dict, limit: int) -> List[Dict]:
        """
        多轮查询策略：先用精确条件，如果结果太少则逐步放宽条件
        确保总能返回一定数量的结果
        """
        results = []

        # 第一轮：城市 + 动漫名 都匹配
        if city and anime_name:
            results = query_locations(city=city, anime_name=anime_name, limit=limit)
        elif city:
            results = query_locations(city=city, limit=limit)
        elif anime_name:
            results = query_locations(anime_name=anime_name, limit=limit)
        else:
            # 无具体条件，返回全部（按权重排序）
            results = query_locations(limit=limit)

        # 如果第一轮结果太少（<3条），放宽城市条件
        if len(results) < 3 and city:
            results = query_locations(anime_name=anime_name, limit=limit) if anime_name else query_locations(limit=limit)

        # 如果加上偏好筛选（拍照/冷门等）后的结果
        if preferences:
            filtered_by_pref = self._apply_preference_filter(results, preferences)
            if len(filtered_by_pref) >= 2:
                results = filtered_by_pref

        return results

    def _apply_preference_filter(self, results: List[Dict], preferences: dict) -> List[Dict]:
        """根据偏好标签过滤结果（软过滤，不做硬排除）"""
        filtered = []
        for r in results:
            priority = 0
            if preferences.get("photo_spot") and r.get("photo_spot"):
                priority += 2
            if preferences.get("quiet_spot") and r.get("quiet_spot"):
                priority += 2
            if preferences.get("crowd_level") and r.get("crowd_level") == preferences["crowd_level"]:
                priority += 1
            if preferences.get("budget_level") and r.get("budget_level") == preferences["budget_level"]:
                priority += 1
            r["_pref_priority"] = priority
            filtered.append(r)

        # 按偏好优先级排序
        filtered.sort(key=lambda x: x.get("_pref_priority", 0), reverse=True)
        return filtered

    def _calculate_score(self, location: Dict, city: str, anime_name: str,
                         preferences: dict, time_info: str) -> float:
        """
        计算单个地点的综合匹配分数
        
        分数组成：
        - 基础权重 (40%)
        - 城市匹配度 (15%)
        - 动漫IP匹配度 (20%)
        - 偏好标签匹配 (15%)
        - 用户历史偏好加成 (10%)
        """
        score = 0.0

        # 1. 基础权重 (0-1.5范围)
        base_weight = location.get("base_weight", 1.0)
        score += base_weight * 0.4

        # 2. 城市匹配
        if city and city in location.get("city", ""):
            score += 0.15

        # 3. 动漫IP匹配
        if anime_name and anime_name in location.get("anime_name", ""):
            score += 0.20

        # 4. 偏好标签匹配
        pref_score = 0.0
        if preferences.get("photo_spot") and location.get("photo_spot"):
            pref_score += 0.05
        if preferences.get("quiet_spot") and location.get("quiet_spot"):
            pref_score += 0.05
        if preferences.get("crowd_level") and location.get("crowd_level") == preferences["crowd_level"]:
            pref_score += 0.025
        if preferences.get("budget_level") and location.get("budget_level") == preferences["budget_level"]:
            pref_score += 0.025
        score += pref_score

        # 5. 用户历史偏好加成（从Feedback Agent记录的偏好权重）
        history_bonus = 0.0
        # 检查城市偏好
        city_key = f"prefer_city_{location.get('city', '')}"
        history_bonus += get_preference_weight(city_key) * 0.03
        # 检查动漫偏好
        anime_key = f"prefer_anime_{location.get('anime_name', '')}"
        history_bonus += get_preference_weight(anime_key) * 0.03
        # 检查标签偏好
        if location.get("photo_spot"):
            history_bonus += get_preference_weight("prefer_photo_spot") * 0.02
        if location.get("quiet_spot"):
            history_bonus += get_preference_weight("prefer_quiet_spot") * 0.02
        score += min(history_bonus, 0.10)  # 历史加成上限0.10

        return score

    def _get_match_level(self, score: float) -> str:
        """根据分数返回匹配等级"""
        if score >= 0.8:
            return "⭐⭐⭐⭐⭐ 强烈推荐"
        elif score >= 0.6:
            return "⭐⭐⭐⭐ 高度匹配"
        elif score >= 0.4:
            return "⭐⭐⭐ 较为匹配"
        elif score >= 0.2:
            return "⭐⭐ 一般相关"
        else:
            return "⭐ 仅供参考"

    def get_available_options(self) -> Dict:
        """
        获取所有可用的筛选选项（供用户参考）
        返回：城市列表、动漫列表、地区列表
        """
        return {
            "cities": get_all_cities(),
            "animes": get_all_anime_names(),
            "regions": get_all_regions(),
        }
