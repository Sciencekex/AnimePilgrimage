"""
数据库管理器模块 (database/db_manager.py)
==========================================
负责：
1. SQLite数据库的创建、连接管理
2. 动漫圣地数据表的初始化与增删改查
3. 用户偏好表的维护
4. 用户反馈记录表的维护

设计思想：轻量本地数据库，所有操作封装为独立方法，便于Agent调用
"""

import sqlite3
import os
from typing import List, Dict, Optional, Tuple


# 数据库文件存放路径
DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DB_PATH = os.path.join(DB_DIR, "anime_pilgrimage.db")


def get_connection() -> sqlite3.Connection:
    """
    获取数据库连接
    每次调用返回新连接，调用方负责关闭
    """
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # 使查询结果支持列名访问
    return conn


def init_database():
    """
    初始化数据库：创建所有表结构
    如果表已存在则跳过（使用IF NOT EXISTS）
    """
    conn = get_connection()
    cursor = conn.cursor()

    # ---- 动漫圣地地点表 ----
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS anime_locations (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            name_cn         TEXT    NOT NULL,          -- 地点中文名
            name_jp         TEXT,                      -- 地点日文名
            anime_name      TEXT    NOT NULL,          -- 关联动漫中文名
            anime_name_jp   TEXT,                      -- 关联动漫日文名
            city            TEXT    NOT NULL,          -- 所在城市
            region          TEXT    NOT NULL,          -- 所在地区（关东/关西/北海道等）
            latitude        REAL,                      -- 纬度
            longitude       REAL,                      -- 经度
            description     TEXT,                      -- 地点介绍
            famous_scene    TEXT,                      -- 名场面描述
            best_time       TEXT,                      -- 最佳打卡时间
            transportation  TEXT,                      -- 交通信息
            tips            TEXT,                      -- 巡礼小贴士
            photo_spot      INTEGER DEFAULT 0,        -- 是否适合拍照（1=是）
            quiet_spot      INTEGER DEFAULT 0,        -- 是否小众冷门（1=是）
            crowd_level     TEXT    DEFAULT '中等',   -- 人流量：少/中等/多
            budget_level    TEXT    DEFAULT '中等',   -- 花费等级：低/中等/高
            base_weight     REAL    DEFAULT 1.0,      -- 基础权重（用于排序）
            -- ==== 学术特征字段（v3 多源数据融合加权推荐算法）====
            accessibility_score REAL DEFAULT 0.5,     -- 交通便利度 0~1（出行时间越短/换乘越少得分越高）
            season_tag       TEXT   DEFAULT '',       -- 动画场景季节（春/夏/秋/冬/全年）
            popularity_score  REAL  DEFAULT 0.5,      -- 跨平台人气得分 0~1（来自番组计划/豆瓣/anitabi评分）
            scene_tag        TEXT   DEFAULT '',       -- 场景类型标签（校园/都市/乡村/海岸/温泉/神社/夜景）
            travel_time_min  INTEGER DEFAULT 60,      -- 最近车站步行/车程分钟数
            transfer_count   INTEGER DEFAULT 1,       -- 换乘次数
            created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ---- 特征权重表（Agent4反馈学习动态调整） ----
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feature_weights (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            weight_key      TEXT    NOT NULL UNIQUE,   -- 权重键（accessibility/season/popularity）
            weight_value    REAL    NOT NULL,          -- 当前权重值
            default_value   REAL    NOT NULL,          -- 默认权重值（用于重置）
            update_count    INTEGER DEFAULT 1,         -- 更新次数
            updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 初始化默认特征权重（论文标准：0.3/0.2/0.5）
    for key, val in [('accessibility', 0.3), ('season', 0.2), ('popularity', 0.5)]:
        cursor.execute("""
            INSERT OR IGNORE INTO feature_weights (weight_key, weight_value, default_value)
            VALUES (?, ?, ?)
        """, (key, val, val))

    # ---- 用户偏好表（记录用户长期偏好，用于个性化推荐） ----
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_preferences (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            preference_key  TEXT    NOT NULL UNIQUE,   -- 偏好键（如 prefer_city_京都）
            preference_value TEXT,                      -- 偏好值
            weight          REAL    DEFAULT 1.0,       -- 偏好权重
            update_count    INTEGER DEFAULT 1,         -- 更新次数（反映偏好强度）
            updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ---- 用户反馈记录表 ----
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_feedback (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            location_id     INTEGER NOT NULL,          -- 关联地点ID
            feedback_type   TEXT    NOT NULL,          -- 反馈类型：like / dislike
            user_comment    TEXT,                      -- 用户备注
            created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (location_id) REFERENCES anime_locations(id)
        )
    """)

    conn.commit()
    conn.close()


def clear_all_data():
    """
    清空所有数据（用于重新初始化）
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM anime_locations")
    cursor.execute("DELETE FROM user_preferences")
    cursor.execute("DELETE FROM user_feedback")
    conn.commit()
    conn.close()


def insert_location(location: Dict) -> int:
    """
    插入一条圣地地点记录
    参数：包含地点各字段的字典
    返回：新记录的ID
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO anime_locations
            (name_cn, name_jp, anime_name, anime_name_jp, city, region,
             latitude, longitude, description, famous_scene, best_time,
             transportation, tips, photo_spot, quiet_spot, crowd_level,
             budget_level, base_weight,
             accessibility_score, season_tag, popularity_score, scene_tag,
             travel_time_min, transfer_count)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?)
    """, (
        location.get("name_cn", ""),
        location.get("name_jp", ""),
        location.get("anime_name", ""),
        location.get("anime_name_jp", ""),
        location.get("city", ""),
        location.get("region", ""),
        location.get("latitude", 0.0),
        location.get("longitude", 0.0),
        location.get("description", ""),
        location.get("famous_scene", ""),
        location.get("best_time", ""),
        location.get("transportation", ""),
        location.get("tips", ""),
        location.get("photo_spot", 0),
        location.get("quiet_spot", 0),
        location.get("crowd_level", "中等"),
        location.get("budget_level", "中等"),
        location.get("base_weight", 1.0),
        # 学术特征字段
        location.get("accessibility_score", 0.5),
        location.get("season_tag", ""),
        location.get("popularity_score", 0.5),
        location.get("scene_tag", ""),
        location.get("travel_time_min", 60),
        location.get("transfer_count", 1),
    ))
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def query_locations(
    city: Optional[str] = None,
    anime_name: Optional[str] = None,
    region: Optional[str] = None,
    photo_spot: Optional[int] = None,
    quiet_spot: Optional[int] = None,
    crowd_level: Optional[str] = None,
    budget_level: Optional[str] = None,
    keyword: Optional[str] = None,
    order_by: str = "base_weight DESC",
    limit: int = 50
) -> List[Dict]:
    """
    多条件查询圣地地点
    所有参数均为可选，支持组合筛选
    返回：地点信息字典列表
    """
    conn = get_connection()
    cursor = conn.cursor()

    conditions = []
    params = []

    if city:
        conditions.append("city LIKE ?")
        params.append(f"%{city}%")
    if anime_name:
        conditions.append("anime_name LIKE ?")
        params.append(f"%{anime_name}%")
    if region:
        conditions.append("region LIKE ?")
        params.append(f"%{region}%")
    if photo_spot is not None:
        conditions.append("photo_spot = ?")
        params.append(photo_spot)
    if quiet_spot is not None:
        conditions.append("quiet_spot = ?")
        params.append(quiet_spot)
    if crowd_level:
        conditions.append("crowd_level = ?")
        params.append(crowd_level)
    if budget_level:
        conditions.append("budget_level = ?")
        params.append(budget_level)
    if keyword:
        conditions.append("(name_cn LIKE ? OR name_jp LIKE ? OR anime_name LIKE ? OR description LIKE ? OR city LIKE ?)")
        kw = f"%{keyword}%"
        params.extend([kw, kw, kw, kw, kw])

    where_clause = " AND ".join(conditions) if conditions else "1=1"
    sql = f"SELECT * FROM anime_locations WHERE {where_clause} ORDER BY {order_by} LIMIT ?"
    params.append(limit)

    cursor.execute(sql, params)
    rows = cursor.fetchall()
    results = [dict(row) for row in rows]
    conn.close()
    return results


def get_location_by_id(location_id: int) -> Optional[Dict]:
    """根据ID获取单个地点信息"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM anime_locations WHERE id = ?", (location_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_cities() -> List[str]:
    """获取数据库中所有不重复的城市名"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT city FROM anime_locations ORDER BY city")
    rows = cursor.fetchall()
    conn.close()
    return [row["city"] for row in rows]


def get_all_anime_names() -> List[str]:
    """获取数据库中所有不重复的动漫名"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT anime_name FROM anime_locations ORDER BY anime_name")
    rows = cursor.fetchall()
    conn.close()
    return [row["anime_name"] for row in rows]


def get_all_regions() -> List[str]:
    """获取数据库中所有不重复的地区"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT region FROM anime_locations ORDER BY region")
    rows = cursor.fetchall()
    conn.close()
    return [row["region"] for row in rows]


# ==================== 用户偏好相关 ====================

def update_preference(key: str, value: str, weight_delta: float = 0.1):
    """
    更新用户偏好
    如果偏好已存在则增加权重，否则新建
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM user_preferences WHERE preference_key = ?", (key,))
    existing = cursor.fetchone()
    if existing:
        new_count = existing["update_count"] + 1
        new_weight = existing["weight"] + weight_delta
        cursor.execute(
            "UPDATE user_preferences SET preference_value=?, weight=?, update_count=?, updated_at=CURRENT_TIMESTAMP WHERE preference_key=?",
            (value, new_weight, new_count, key)
        )
    else:
        cursor.execute(
            "INSERT INTO user_preferences (preference_key, preference_value, weight) VALUES (?, ?, ?)",
            (key, value, 1.0 + weight_delta)
        )
    conn.commit()
    conn.close()


def get_all_preferences() -> List[Dict]:
    """获取所有用户偏好"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM user_preferences ORDER BY weight DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_preference_weight(key: str) -> float:
    """获取某个偏好键的权重"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT weight FROM user_preferences WHERE preference_key = ?", (key,))
    row = cursor.fetchone()
    conn.close()
    return row["weight"] if row else 0.0


# ==================== 用户反馈相关 ====================

def record_feedback(location_id: int, feedback_type: str, comment: str = ""):
    """
    记录用户反馈
    feedback_type: 'like' 或 'dislike'
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO user_feedback (location_id, feedback_type, user_comment) VALUES (?, ?, ?)",
        (location_id, feedback_type, comment)
    )
    conn.commit()
    conn.close()


def get_feedback_stats() -> Dict:
    """获取反馈统计"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT feedback_type, COUNT(*) as cnt FROM user_feedback GROUP BY feedback_type")
    rows = cursor.fetchall()
    conn.close()
    stats = {"like": 0, "dislike": 0}
    for row in rows:
        stats[row["feedback_type"]] = row["cnt"]
    return stats


def get_liked_location_ids() -> List[int]:
    """获取用户点赞过的地点ID列表"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT location_id FROM user_feedback WHERE feedback_type = 'like'")
    rows = cursor.fetchall()
    conn.close()
    return [row["location_id"] for row in rows]


# ==================== 特征权重（Agent4反馈学习） ====================

def get_feature_weight(key: str) -> float:
    """获取某个特征维度的动态权重"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT weight_value FROM feature_weights WHERE weight_key = ?", (key,))
    row = cursor.fetchone()
    conn.close()
    return row["weight_value"] if row else 0.3


def get_all_feature_weights() -> Dict[str, float]:
    """获取所有特征权重 {accessibility: 0.3, season: 0.2, popularity: 0.5}"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT weight_key, weight_value, default_value FROM feature_weights")
    rows = cursor.fetchall()
    conn.close()
    return {row["weight_key"]: row["weight_value"] for row in rows}


def update_feature_weight(key: str, delta: float):
    """调整特征权重（delta正=增加，负=减少），归一化保证总和=1"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT weight_value FROM feature_weights WHERE weight_key = ?", (key,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return
    new_val = max(0.05, min(0.80, row["weight_value"] + delta))
    cursor.execute(
        "UPDATE feature_weights SET weight_value=?, update_count=update_count+1, updated_at=CURRENT_TIMESTAMP WHERE weight_key=?",
        (new_val, key)
    )
    # 归一化：确保三个权重之和=1.0
    cursor.execute("SELECT weight_key, weight_value FROM feature_weights")
    all_weights = {r["weight_key"]: r["weight_value"] for r in cursor.fetchall()}
    if key in all_weights:
        other_keys = [k for k in all_weights if k != key]
        if len(other_keys) == 2:
            ratio_sum = all_weights[other_keys[0]] + all_weights[other_keys[1]]
            if ratio_sum > 0:
                remain = 1.0 - new_val
                for ok in other_keys:
                    adjusted = remain * (all_weights[ok] / ratio_sum)
                    cursor.execute(
                        "UPDATE feature_weights SET weight_value=? WHERE weight_key=?",
                        (round(adjusted, 4), ok)
                    )
    conn.commit()
    conn.close()


def reset_feature_weights():
    """重置特征权重为默认值（0.3/0.2/0.5）"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE feature_weights SET weight_value=default_value, update_count=0")
    conn.commit()
    conn.close()
