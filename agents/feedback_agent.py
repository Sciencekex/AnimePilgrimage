"""
Agent 4: 用户反馈迭代Agent (agents/feedback_agent.py)
=======================================================
职责：
1. 接收用户对推荐结果的点赞/不喜欢反馈
2. 本地持久化记录用户偏好
3. 根据反馈自动调整各维度权重
4. 实现轻量级「自主学习」能力——下次推荐自动优化

设计思想：
- 反馈驱动学习：每次用户的like/dislike都会更新偏好权重
- 多维度权重：城市偏好、动漫IP偏好、标签偏好（拍照/冷门等）
- 体现Agent「反馈-学习」闭环能力
"""

from typing import Dict, List
from database.db_manager import (
    get_location_by_id, record_feedback, update_preference,
    get_feedback_stats, get_all_preferences,
    get_liked_location_ids
)


class FeedbackAgent:
    """
    用户反馈迭代Agent
    =================
    学习层：通过对用户反馈的学习，逐步优化推荐结果
    
    学习机制：
    1. 点赞 → 增加该地点相关特征（城市、动漫、标签）的偏好权重
    2. 不喜欢 → 轻微降低相关权重（但不做硬性排除）
    3. 权重随反馈次数累积，体现偏好强度
    """

    def __init__(self):
        self.agent_name = "反馈学习Agent（Feedback）"

    def process_like(self, location_id: int, comment: str = "") -> Dict:
        """
        处理用户「点赞」反馈
        
        操作：
        1. 记录反馈到数据库
        2. 更新相关偏好权重（城市、动漫IP、标签）
        3. 返回权重更新摘要
        """
        if location_id <= 0:
            return {"status": "error", "message": "无效的地点ID"}

        location = get_location_by_id(location_id)
        if not location:
            return {"status": "error", "message": f"未找到ID为{location_id}的地点"}

        # 记录反馈
        record_feedback(location_id, "like", comment)

        # 更新多维度偏好权重
        updates = []

        # 城市偏好
        city = location.get("city", "")
        if city:
            update_preference(f"prefer_city_{city}", city, 0.15)
            updates.append(f"城市偏好「{city}」+0.15")

        # 动漫IP偏好
        anime = location.get("anime_name", "")
        if anime:
            update_preference(f"prefer_anime_{anime}", anime, 0.15)
            updates.append(f"动漫偏好「{anime}」+0.15")

        # 地区偏好
        region = location.get("region", "")
        if region:
            update_preference(f"prefer_region_{region}", region, 0.10)
            updates.append(f"地区偏好「{region}」+0.10")

        # 标签偏好
        if location.get("photo_spot"):
            update_preference("prefer_photo_spot", "true", 0.08)
            updates.append("拍照打卡偏好 +0.08")
        if location.get("quiet_spot"):
            update_preference("prefer_quiet_spot", "true", 0.08)
            updates.append("小众冷门偏好 +0.08")
        if location.get("budget_level"):
            update_preference(f"prefer_budget_{location['budget_level']}", location["budget_level"], 0.05)
            updates.append(f"预算偏好「{location['budget_level']}」+0.05")
        if location.get("crowd_level"):
            update_preference(f"prefer_crowd_{location['crowd_level']}", location["crowd_level"], 0.05)
            updates.append(f"人流量偏好「{location['crowd_level']}」+0.05")

        return {
            "status": "success",
            "action": "like",
            "location": location.get("name_cn", ""),
            "updates": updates,
            "message": f"已记录对「{location.get('name_cn', '')}」的喜欢！系统已自动更新你的偏好权重 (◕‿◕✿)",
        }

    def process_dislike(self, location_id: int, comment: str = "") -> Dict:
        """
        处理用户「不喜欢」反馈
        
        与like类似但权重调整幅度较小（轻度负反馈）
        """
        if location_id <= 0:
            return {"status": "error", "message": "无效的地点ID"}

        location = get_location_by_id(location_id)
        if not location:
            return {"status": "error", "message": f"未找到ID为{location_id}的地点"}

        # 记录反馈
        record_feedback(location_id, "dislike", comment)

        # 轻微降低相关权重
        updates = []

        city = location.get("city", "")
        if city:
            update_preference(f"prefer_city_{city}", city, -0.05)
            updates.append(f"城市偏好「{city}」-0.05")

        anime = location.get("anime_name", "")
        if anime:
            update_preference(f"prefer_anime_{anime}", anime, -0.05)
            updates.append(f"动漫偏好「{anime}」-0.05")

        return {
            "status": "success",
            "action": "dislike",
            "location": location.get("name_cn", ""),
            "updates": updates,
            "message": f"已记录对「{location.get('name_cn', '')}」的不喜欢。下次推荐时会适当调整～",
        }

    def get_learning_status(self) -> Dict:
        """
        获取当前学习状态与偏好画像
        
        返回：
            - 反馈统计（点赞数/不喜欢数）
            - 当前偏好权重分布
            - 用户画像总结
        """
        stats = get_feedback_stats()
        all_prefs = get_all_preferences()

        # 构建用户画像
        profile = {
            "preferred_cities": [],
            "preferred_animes": [],
            "preferred_tags": [],
        }

        for pref in all_prefs:
            key = pref["preference_key"]
            value = pref["preference_value"]
            weight = pref["weight"]
            if key.startswith("prefer_city_") and weight > 1.0:
                profile["preferred_cities"].append(value)
            elif key.startswith("prefer_anime_") and weight > 1.0:
                profile["preferred_animes"].append(value)
            elif key.startswith("prefer_") and weight > 1.0 and "city" not in key and "anime" not in key and "region" not in key and "budget" not in key and "crowd" not in key:
                profile["preferred_tags"].append(key.replace("prefer_", ""))

        return {
            "total_likes": stats.get("like", 0),
            "total_dislikes": stats.get("dislike", 0),
            "total_preferences": len(all_prefs),
            "profile": profile,
            "all_preferences": all_prefs,
        }

    def generate_profile_summary(self) -> str:
        """
        生成用户画像的可读摘要
        """
        status = self.get_learning_status()

        lines = []
        lines.append("")
        lines.append("  ┌─ 🧠 你的巡礼偏好画像 ───────────────────────────────┐")
        lines.append(f"  │  👍 累计点赞：{status['total_likes']}次                                         │")
        lines.append(f"  │  👎 累计不喜欢：{status['total_dislikes']}次                                     │")
        lines.append(f"  │  📊 有效偏好：{status['total_preferences']}条                                       │")
        lines.append("  │                                                        │")

        if status["profile"]["preferred_cities"]:
            cities = "、".join(status["profile"]["preferred_cities"][:5])
            lines.append(f"  │  🏙️ 偏好的城市：{self._pad_right(cities, 40)}│")

        if status["profile"]["preferred_animes"]:
            animes = "、".join(status["profile"]["preferred_animes"][:5])
            lines.append(f"  │  🎬 偏好的动漫：{self._pad_right(animes, 40)}│")

        if status["all_preferences"]:
            top_prefs = sorted(status["all_preferences"], key=lambda x: x["weight"], reverse=True)[:5]
            lines.append("  │  ── TOP5偏好权重 ──                               │")
            for p in top_prefs:
                name = p["preference_key"].replace("prefer_", "").replace("_", " ")
                w = p["weight"]
                bar = "█" * min(int(w * 5), 20)
                lines.append(f"  │    {self._pad_right(name, 25)} [{bar}] {w:.2f}  │")

        lines.append("  └────────────────────────────────────────────────────────┘")
        lines.append("")

        return "\n".join(lines)

    def _pad_right(self, s: str, width: int) -> str:
        """右侧填充空格到指定宽度（考虑中文字符宽度）"""
        display_width = sum(2 if '\u4e00' <= c <= '\u9fff' or '\u3000' <= c <= '\u303f' or '\uff00' <= c <= '\uffef' else 1 for c in s)
        if display_width < width:
            s += " " * (width - display_width)
        return s

    def reset_all_feedback(self):
        """
        重置所有反馈数据（用于重新开始）
        实现方式：将所有权重重置为默认值
        """
        from database.db_manager import get_connection
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM user_feedback")
        cursor.execute("DELETE FROM user_preferences")
        conn.commit()
        conn.close()
        return {"status": "success", "message": "所有反馈数据已重置，系统将重新学习你的偏好～"}
