"""
Agent 2: 圣地数据匹配检索Agent (agents/matching_agent.py)
===========================================================
职责：
1. 接收NLU Agent解析后的结构化需求
2. 对接双数据源：
   - 本地SQLite动漫圣地数据库（50+条精选数据）
   - anitabi.cn开放API（7985部动漫，数万取景地点）
3. 多条件筛选 + 权重排序 + 双源结果融合
4. 综合用户偏好（来自Feedback Agent的权重调整）
5. 输出匹配度由高到低的巡礼地点列表

多源融合策略：
- 本地数据优先（精确度高，有文案和贴士）
- 远程API补充（覆盖范围广，含实地截图）
- 去重：同动漫+同城市的地点去重
- 来源标注：每条结果标记 `_source` 字段
"""

from typing import Dict, List, Optional
from database.db_manager import (
    query_locations, get_preference_weight,
    get_liked_location_ids, get_all_anime_names, get_all_cities, get_all_regions
)
from utils.anitabi_client import get_anitabi_client


class MatchingAgent:
    """
    圣地数据匹配检索Agent (多源融合版)
    ====================================
    决策层：从本地SQLite + 远程anitabi API中筛选并排序最匹配的巡礼地点
    
    排序算法：
    总分 = 基础权重 + 条件匹配加分 + 用户偏好加成
    本地数据默认权重稍高（因为有详细文案）
    """

    def __init__(self):
        self.agent_name = "数据匹配Agent（Matcher·多源）"

    def search(self, structured_query: Dict, limit: int = 10,
               enable_remote: bool = True) -> List[Dict]:
        """
        根据结构化需求查询匹配的圣地地点（双源融合版）
        
        参数：
            structured_query: NLU Agent输出的结构化需求字典
            limit: 返回结果数量上限
            enable_remote: 是否启用anitabi.cn远程数据源
        
        返回：
            排序后的地点列表（匹配度从高到低），每条包含 _source 字段
        """
        city = structured_query.get("city", "")
        anime_name = structured_query.get("anime", "")
        preferences = structured_query.get("preferences", {})
        time_info = structured_query.get("time", "")

        all_results = []

        # ---- 第一阶段：本地SQLite查询 ----
        local_results = self._multi_pass_query(city, anime_name, preferences, limit * 2)
        for loc in local_results:
            loc['_source'] = 'local'
            loc['_source_label'] = '💾 本地数据库'
            score = self._calculate_score(loc, city, anime_name, preferences, time_info)
            loc["match_score"] = round(score, 2)
            all_results.append(loc)

        # ---- 第二阶段：anitabi.cn远程API查询 ----
        if enable_remote:
            remote_results = self._search_anitabi(city, anime_name, preferences, limit * 2)
            for loc in remote_results:
                dedup_key = f"{loc.get('anime_name','')}_{loc.get('city','')}_{loc.get('name_cn','')}"
                # 简单去重：与本地结果对比
                is_dup = False
                for lr in local_results:
                    if lr.get('anime_name','') == loc.get('anime_name','') and \
                       lr.get('city','') == loc.get('city','') and \
                       lr.get('name_cn','') == loc.get('name_cn',''):
                        is_dup = True
                        break
                if is_dup:
                    continue

                score = self._calculate_remote_score(loc, city, anime_name, preferences)
                loc["match_score"] = round(score, 2)
                loc['_source'] = 'anitabi'
                loc['_source_label'] = '🔗 anitabi.cn'
                all_results.append(loc)

        # ---- 第三阶段：排序输出 ----
        all_results.sort(key=lambda x: x.get("match_score", 0), reverse=True)

        # 添加匹配等级标注
        for r in all_results:
            r["match_level"] = self._get_match_level(r.get("match_score", 0))

        return all_results[:limit]

    # ==================== 本地SQLite查询（保留原逻辑） ====================

    def _multi_pass_query(self, city: str, anime_name: str, preferences: dict, limit: int) -> List[Dict]:
        """多轮查询策略"""
        results = []

        if city and anime_name:
            results = query_locations(city=city, anime_name=anime_name, limit=limit)
        elif city:
            results = query_locations(city=city, limit=limit)
        elif anime_name:
            results = query_locations(anime_name=anime_name, limit=limit)
        else:
            results = query_locations(limit=limit)

        if len(results) < 3 and city:
            results = query_locations(anime_name=anime_name, limit=limit) if anime_name else query_locations(limit=limit)

        if preferences:
            filtered_by_pref = self._apply_preference_filter(results, preferences)
            if len(filtered_by_pref) >= 2:
                results = filtered_by_pref

        return results

    def _apply_preference_filter(self, results: List[Dict], preferences: dict) -> List[Dict]:
        """根据偏好标签过滤结果"""
        filtered = []
        for r in results:
            priority = 0
            if preferences.get("photo_spot") and r.get("photo_spot"):
                priority += 2
            if preferences.get("quiet_spot") and r.get("quiet_spot"):
                priority += 2
            if preferences.get("crowd_level") and r.get("crowd_level") == preferences.get("crowd_level", "中等"):
                priority += 1
            if preferences.get("budget_level") and r.get("budget_level") == preferences.get("budget_level", "中等"):
                priority += 1
            r["_pref_priority"] = priority
            filtered.append(r)
        filtered.sort(key=lambda x: x.get("_pref_priority", 0), reverse=True)
        return filtered

    # ==================== anitabi.cn远程查询 ====================

    def _search_anitabi(self, city: str, anime_name: str, preferences: dict, limit: int) -> List[Dict]:
        """从anitabi.cn API搜索匹配的地点"""
        try:
            client = get_anitabi_client()
        except Exception:
            return []

        # 策略1：如果有动漫名，先搜索动漫
        matched_animes = []
        if anime_name:
            matched_animes = client.search_anime(anime_name, limit=3)
        elif city:
            matched_animes = client.search_anime_by_city(city, limit=5)
        else:
            # 无具体条件时不调用远程API（太慢且无意义）
            return []

        # 为每个匹配的动漫获取地点数据
        all_points = []
        for anime in matched_animes[:3]:  # 最多查3部动漫的地点
            bid = anime.get('id')
            if not bid:
                continue
            try:
                points = client.get_points(bid)
                all_points.extend(points)
            except Exception:
                continue

        # 按条件过滤和限制
        if city:
            city_lower = city.lower()
            all_points = [p for p in all_points if city_lower in (p.get('city') or '').lower()]

        return all_points[:limit]

    # ==================== 评分算法 ====================

    def _calculate_score(self, location: Dict, city: str, anime_name: str,
                         preferences: dict, time_info: str) -> float:
        """本地SQLite数据评分（含详细文案，最高可达1.0+）"""
        score = 0.0
        base_weight = location.get("base_weight", 1.0)
        score += base_weight * 0.4

        if city and city in location.get("city", ""):
            score += 0.15
        if anime_name and anime_name in location.get("anime_name", ""):
            score += 0.20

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

        history_bonus = 0.0
        city_key = f"prefer_city_{location.get('city', '')}"
        history_bonus += get_preference_weight(city_key) * 0.03
        anime_key = f"prefer_anime_{location.get('anime_name', '')}"
        history_bonus += get_preference_weight(anime_key) * 0.03
        if location.get("photo_spot"):
            history_bonus += get_preference_weight("prefer_photo_spot") * 0.02
        if location.get("quiet_spot"):
            history_bonus += get_preference_weight("prefer_quiet_spot") * 0.02
        score += min(history_bonus, 0.10)

        return score

    def _calculate_remote_score(self, location: Dict, city: str, anime_name: str,
                                 preferences: dict) -> float:
        """远程anitabi数据评分（无详细文案，最高约0.7）"""
        score = 0.25  # 基础分（比本地低，因为缺少详细文案）

        if city and city in location.get("city", ""):
            score += 0.18
        if anime_name and anime_name in location.get("anime_name", ""):
            score += 0.22

        if preferences.get("photo_spot") and location.get("photo_spot"):
            score += 0.03
        if preferences.get("quiet_spot") and location.get("quiet_spot"):
            score += 0.03

        history_bonus = 0.0
        city_key = f"prefer_city_{location.get('city', '')}"
        history_bonus += get_preference_weight(city_key) * 0.02
        anime_key = f"prefer_anime_{location.get('anime_name', '')}"
        history_bonus += get_preference_weight(anime_key) * 0.02
        score += min(history_bonus, 0.08)

        return score

    def _get_match_level(self, score: float) -> str:
        """根据分数返回匹配等级"""
        if score >= 0.8:
            return "强烈推荐"
        elif score >= 0.6:
            return "高度匹配"
        elif score >= 0.4:
            return "较为匹配"
        elif score >= 0.2:
            return "一般相关"
        else:
            return "仅供参考"

    # ==================== 点数获取（anitabi详细数据） ====================

    def get_anitabi_points(self, bangumi_id: int) -> List[Dict]:
        """获取指定动漫的所有anitabi取景地点（完整数据含截图）"""
        try:
            client = get_anitabi_client()
            return client.get_points(bangumi_id)
        except Exception:
            return []

    def search_anitabi_anime(self, keyword: str, limit: int = 10) -> List[Dict]:
        """搜索anitabi动漫"""
        try:
            client = get_anitabi_client()
            return client.search_anime(keyword, limit)
        except Exception:
            return []

    def get_anitabi_stats(self) -> Dict:
        """获取anitabi数据源统计"""
        try:
            client = get_anitabi_client()
            return client.get_index_stats()
        except Exception:
            return {'total': 0, 'cities': [], 'cached': False}

    # ==================== 选项聚合 ====================

    def get_available_options(self, include_remote: bool = False) -> Dict:
        """
        获取所有可用的筛选选项（本地+远程聚合）
        """
        result = {
            "cities": get_all_cities(),
            "animes": get_all_anime_names(),
            "regions": get_all_regions(),
        }

        if include_remote:
            try:
                stats = self.get_anitabi_stats()
                result["remote_total"] = stats.get("total", 0)
                result["remote_cities"] = stats.get("cities", [])
                result["remote_cached"] = stats.get("cached", False)
            except Exception:
                result["remote_total"] = 0
                result["remote_cities"] = []

        return result
