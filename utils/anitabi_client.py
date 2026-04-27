"""
anitabi.cn 开放API客户端 (utils/anitabi_client.py)
==================================================
封装对 https://api.anitabi.cn 的HTTP请求，
提供动漫索引缓存、关键词搜索、地点数据获取功能。

API端点:
  GET /bangumi           → 全部动漫列表（7985部，约15MB）
  GET /bangumi/{id}      → 单部动漫详情
  GET /bangumi/{id}/points → 该动漫的所有取景地点

设计原则：
  - 首次启动时缓存轻量索引（id/cn/title/city/geo），避免重复下载15MB
  - 地点数据按需获取，带超时和错误处理
  - 返回格式与本地SQLite数据兼容，便于多源融合
"""

import json
import os
import time
import urllib.request
import urllib.error
from typing import List, Dict, Optional

# API基础地址
API_BASE = "https://api.anitabi.cn"
IMAGE_BASE = "https://image.anitabi.cn"

# 缓存文件路径
CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
CACHE_FILE = os.path.join(CACHE_DIR, "anitabi_index_cache.json")
CACHE_TTL = 86400  # 缓存有效期：24小时

# 请求头
HEADERS = {
    'User-Agent': 'AnimePilgrimage/2.0 (MultiSource; https://github.com/anitabi)',
    'Accept': 'application/json',
}


class AnitabiClient:
    """
    anitabi.cn API客户端
    
    核心缓存策略：
    - bangumi_index: 轻量索引 {id: {cn, title, city, geo, cover}}
    - 首次启动时从API下载完整列表，解析后缓存为精简JSON
    - 24小时内直接使用缓存，超时后重新下载
    """

    def __init__(self):
        self._index: Optional[Dict[int, dict]] = None
        self._index_loaded = False
        os.makedirs(CACHE_DIR, exist_ok=True)

    # ==================== 缓存索引管理 ====================

    def _load_index_from_cache(self) -> bool:
        """尝试从本地缓存加载索引"""
        if not os.path.exists(CACHE_FILE):
            return False
        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                cached = json.load(f)
            if time.time() - cached.get('_cached_at', 0) > CACHE_TTL:
                return False  # 缓存过期
            self._index = cached.get('_data', {})
            self._index_loaded = True
            return True
        except Exception:
            return False

    def _save_index_to_cache(self):
        """将当前索引保存到本地缓存"""
        try:
            with open(CACHE_FILE, 'w', encoding='utf-8') as f:
                json.dump({
                    '_cached_at': time.time(),
                    '_data': self._index,
                }, f, ensure_ascii=False)
        except Exception:
            pass

    def _download_index(self) -> Dict[int, dict]:
        """
        从API下载完整动漫列表，解析为精简索引
        返回: {bangumi_id: {cn, title, city, geo, cover, cat}}
        """
        url = f"{API_BASE}/bangumi"
        req = urllib.request.Request(url, headers=HEADERS)
        resp = urllib.request.urlopen(req, timeout=30)
        raw = resp.read().decode('utf-8')
        raw_list = json.loads(raw)

        index = {}
        for item in raw_list:
            bid = item.get('id')
            if not bid:
                continue
            geo = item.get('geo', [])
            index[bid] = {
                'id': bid,
                'cn': item.get('cn', ''),
                'title': item.get('title', ''),
                'city': item.get('city', ''),
                'geo': geo if isinstance(geo, list) and len(geo) == 2 else [],
                'cover': item.get('cover', ''),
                'cat': item.get('cat', ''),
                'fade': item.get('fade', 0),
                '_source': 'anitabi.cn',
            }
        return index

    def ensure_index_loaded(self):
        """确保索引已加载（使用缓存或重新下载）"""
        if self._index_loaded:
            return
        if self._load_index_from_cache():
            return
        self._index = self._download_index()
        self._save_index_to_cache()
        self._index_loaded = True

    def force_refresh_index(self):
        """强制刷新索引（忽略缓存）"""
        self._index = self._download_index()
        self._save_index_to_cache()
        self._index_loaded = True

    # ==================== 搜索与查询 ====================

    def search_anime(self, keyword: str, limit: int = 20) -> List[Dict]:
        """
        关键词搜索动漫
        
        搜索范围：中文名(cn)、日文名(title)、城市(city)
        """
        self.ensure_index_loaded()
        if not self._index:
            return []

        keyword_lower = keyword.lower()
        results = []

        for bid, info in self._index.items():
            score = 0
            cn = (info.get('cn') or '').lower()
            title = (info.get('title') or '').lower()
            city = (info.get('city') or '').lower()

            if keyword_lower in cn:
                score += 3
            if keyword_lower in title:
                score += 2
            if keyword_lower in city:
                score += 1

            if score > 0:
                results.append({**info, '_match_score': score})

        results.sort(key=lambda x: x['_match_score'], reverse=True)
        return results[:limit]

    def search_anime_by_city(self, city: str, limit: int = 20) -> List[Dict]:
        """按城市搜索动漫"""
        self.ensure_index_loaded()
        if not self._index:
            return []

        city_lower = city.lower()
        results = []

        for bid, info in self._index.items():
            if city_lower in (info.get('city') or '').lower():
                results.append(info)

        return results[:limit]

    def get_anime_detail(self, bangumi_id: int) -> Optional[Dict]:
        """获取单部动漫详情"""
        url = f"{API_BASE}/bangumi/{bangumi_id}"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            resp = urllib.request.urlopen(req, timeout=10)
            detail = json.loads(resp.read().decode('utf-8'))
            detail['_source'] = 'anitabi.cn'
            return detail
        except Exception:
            # 回退到缓存索引
            self.ensure_index_loaded()
            return self._index.get(bangumi_id) if self._index else None

    def get_points(self, bangumi_id: int) -> List[Dict]:
        """
        获取某部动漫的所有取景地点数据
        
        返回格式（与本地SQLite兼容）：
        {
            'id': str,           # 地点ID
            'name_cn': str,      # 中文名
            'name_jp': str,      # 日文名
            'anime_name': str,   # 动漫名（从索引补充）
            'city': str,         # 城市
            'latitude': float,   # 纬度
            'longitude': float,  # 经度
            'image': str,        # 截图URL
            'ep': int,           # 出现集数
            's': int,            # 出现秒数
            'origin': str,       # 图片来源标注
            'originURL': str,    # 图片来源链接
            '_source': 'anitabi.cn',  # 数据来源标记
        }
        """
        url = f"{API_BASE}/bangumi/{bangumi_id}/points"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            resp = urllib.request.urlopen(req, timeout=15)
            data = json.loads(resp.read().decode('utf-8'))
            points = data.get('points', [])
        except Exception:
            return []

        # 获取动漫信息补充
        self.ensure_index_loaded()
        anime_info = self._index.get(bangumi_id, {}) if self._index else {}

        normalized = []
        for pt in points:
            geo = pt.get('geo', [0, 0])
            image_path = pt.get('image', '')
            # 构建完整图片URL
            if image_path and not image_path.startswith('http'):
                image_url = f"{IMAGE_BASE}{image_path}" if image_path.startswith('/') else f"{IMAGE_BASE}/{image_path}"
            else:
                image_url = image_path

            normalized.append({
                'id': pt.get('id', ''),
                'name_cn': pt.get('cn', pt.get('name', '')),
                'name_jp': pt.get('name', ''),
                'anime_name': anime_info.get('cn', ''),
                'anime_name_jp': anime_info.get('title', ''),
                'city': anime_info.get('city', ''),
                'region': '',
                'latitude': geo[0] if len(geo) > 0 else 0,
                'longitude': geo[1] if len(geo) > 1 else 0,
                'image': image_url,
                'cover': f"{IMAGE_BASE}{anime_info.get('cover', '')}" if anime_info.get('cover') else '',
                'ep': pt.get('ep', 0),
                's': pt.get('s', 0),
                'origin': pt.get('origin', 'anitabi.cn'),
                'originURL': pt.get('originURL', ''),
                'best_time': '',
                'transportation': '',
                'tips': '',
                'description': '',
                'famous_scene': '',
                'photo_spot': False,
                'quiet_spot': False,
                'crowd_level': '中等',
                'budget_level': '中等',
                'match_score': 0.5,  # 默认匹配分数（会根据搜索关键词调整）
                '_source': 'anitabi.cn',
                '_source_label': '🔗 anitabi.cn',
                '_bangumi_id': bangumi_id,
            })

        return normalized

    def get_index_stats(self) -> Dict:
        """获取索引统计信息"""
        self.ensure_index_loaded()
        if not self._index:
            return {'total': 0, 'cities': []}

        cities = set()
        for info in self._index.values():
            c = info.get('city', '')
            if c:
                cities.add(c)

        return {
            'total': len(self._index),
            'cities': sorted(list(cities)),
            'cached': os.path.exists(CACHE_FILE),
        }


# 全局单例
_anitabi_client: Optional[AnitabiClient] = None


def get_anitabi_client() -> AnitabiClient:
    """获取anitabi客户端单例"""
    global _anitabi_client
    if _anitabi_client is None:
        _anitabi_client = AnitabiClient()
    return _anitabi_client
