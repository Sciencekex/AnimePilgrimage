"""
Agent 2: 数据检索与特征计算Agent (agents/matching_agent.py)
=============================================================
职责：
1. 接收NLU Agent输出的偏好向量
2. 从本地SQLite + anitabi.cn API双源检索圣地数据
3. 为每个候选地点计算3项核心特征得分：
   - 交通便利度 (accessibility_score)
   - 季节适配度 (season_score)
   - 跨平台人气 (popularity_score)
4. 输出带特征得分的地点列表供Agent3融合排序

决策层：数据检索 + 特征计算
"""

from typing import Dict, List, Optional
from database.db_manager import (
    query_locations, get_preference_weight,
    get_all_anime_names, get_all_cities, get_all_regions
)
from utils.anitabi_client import get_anitabi_client
from utils.feature_engine import calculate_location_features


class MatchingAgent:
    """数据检索与特征计算Agent（学术版）"""

    def __init__(self):
        self.agent_name = "数据检索与特征计算Agent（Matcher·学术版）"

    def search(self, structured_query: Dict, limit: int = 10,
               enable_remote: bool = True) -> List[Dict]:
        """
        双源检索 + 特征计算
        
        参数:
          structured_query: 包含 city, anime, query_season, preferences
          enable_remote: 是否启用anitabi.cn远程数据源
        
        返回: 带3项特征得分+final_score的地点列表
        """
        city = structured_query.get("city", "")
        anime_name = structured_query.get("anime", "")
        query_season = structured_query.get("query_season", "")
        preferences = structured_query.get("preferences", {})

        all_results = []

        # ==== 来源1: 本地SQLite ====
        local_results = self._local_query(city, anime_name, preferences, limit * 2)
        for loc in local_results:
            features = calculate_location_features(dict(loc), query_season)
            loc_dict = dict(loc)
            loc_dict.update(features)
            loc_dict['_source'] = 'local'
            loc_dict['_source_label'] = '本地数据库'
            all_results.append(loc_dict)

        # ==== 来源2: anitabi.cn API ====
        if enable_remote:
            remote_results = self._remote_query(city, anime_name, query_season, limit * 2)
            # 去重
            for rloc in remote_results:
                is_dup = False
                for lr in all_results:
                    if (lr.get('anime_name','') == rloc.get('anime_name','') and
                        lr.get('name_cn','') == rloc.get('name_cn','')):
                        is_dup = True
                        break
                if not is_dup:
                    all_results.append(rloc)

        # 按 final_score 降序排序
        all_results.sort(key=lambda x: x.get("final_score", 0), reverse=True)
        return all_results[:limit]

    def _local_query(self, city: str, anime_name: str, preferences: dict, limit: int) -> List[Dict]:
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
        return results

    def _remote_query(self, city: str, anime_name: str, query_season: str, limit: int) -> List[Dict]:
        try:
            client = get_anitabi_client()
        except Exception:
            return []

        matched = []
        if anime_name:
            matched = client.search_anime(anime_name, limit=3)
        elif city:
            matched = client.search_anime_by_city(city, limit=5)
        else:
            return []

        all_points = []
        for anime in matched[:3]:
            bid = anime.get('id')
            if not bid:
                continue
            try:
                points = client.get_points(bid)
                for pt in points:
                    pt['_source'] = 'anitabi'
                    pt['_source_label'] = 'anitabi.cn'
                    # 远程数据默认特征
                    pt['accessibility_score'] = 0.5
                    pt['season_score'] = 0.5
                    pt['popularity_score'] = 0.4
                    pt['final_score'] = 0.45
                    pt['reasoning'] = '来自anitabi.cn开放数据，数据量丰富但缺少本地精细化评分'
                    pt['formula'] = 'remote: default=0.45'
                    pt['accessibility_contrib'] = 0.15
                    pt['season_contrib'] = 0.10
                    pt['popularity_contrib'] = 0.20
                all_points.extend(points)
            except Exception:
                continue

        if city:
            city_lower = city.lower()
            all_points = [p for p in all_points if city_lower in (p.get('city') or '').lower()]

        return all_points[:limit]

    def get_available_options(self, include_remote: bool = False) -> Dict:
        result = {
            "cities": get_all_cities(),
            "animes": get_all_anime_names(),
            "regions": get_all_regions(),
        }
        if include_remote:
            try:
                stats = self.get_anitabi_stats()
                result["remote_total"] = stats.get("total", 0)
            except Exception:
                result["remote_total"] = 0
        return result

    def search_anitabi_anime(self, keyword: str, limit: int = 10) -> List[Dict]:
        try:
            return get_anitabi_client().search_anime(keyword, limit)
        except Exception:
            return []

    def get_anitabi_points(self, bangumi_id: int) -> List[Dict]:
        try:
            return get_anitabi_client().get_points(bangumi_id)
        except Exception:
            return []

    def get_anitabi_stats(self) -> Dict:
        try:
            return get_anitabi_client().get_index_stats()
        except Exception:
            return {'total': 0, 'cities': [], 'cached': False}
