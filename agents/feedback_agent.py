"""
Agent 4: 反馈迭代Agent（学术版）(agents/feedback_agent.py)
===========================================================
职责：
1. 接收用户对推荐结果的点赞/不喜欢反馈
2. 记录反馈到SQLite
3. 动态微调3项特征权重（accessibility/season/popularity）
4. 归一化保证权重之和=1.0
5. 构建用户偏好画像

反馈-学习闭环：
  点赞   → 增加该地点高得分的特征维度权重
  不喜欢 → 降低该地点高得分的特征维度权重

学习层：反馈驱动特征权重自适应
"""

from typing import Dict, List
from database.db_manager import (
    get_location_by_id, record_feedback, update_preference,
    get_feedback_stats, get_all_preferences,
    update_feature_weight, get_all_feature_weights, reset_feature_weights
)


class FeedbackAgent:
    """反馈迭代Agent（学术版·特征权重自适应）"""

    def __init__(self):
        self.agent_name = "反馈学习Agent（Feedback·学术版）"

    def process_like(self, location_id: int, comment: str = "") -> Dict:
        """
        处理点赞反馈 → 微调特征权重
        
        学习策略:
          找出该地点得分最高的特征维度，增加其权重+0.03
        """
        location = get_location_by_id(location_id)
        if not location:
            return {"status": "error", "message": f"未找到ID={location_id}的地点"}

        record_feedback(location_id, "like", comment)

        # 提取该地点的主要特征方向
        updates = self._apply_feature_learning(location, delta=0.03)

        return {
            "status": "success",
            "action": "like",
            "location": location.get("name_cn", ""),
            "updates": updates,
            "current_weights": get_all_feature_weights(),
            "message": f"已记录点赞！特征权重已微调 (当前: A={get_all_feature_weights().get('accessibility',0.3):.2f} S={get_all_feature_weights().get('season',0.2):.2f} P={get_all_feature_weights().get('popularity',0.5):.2f})",
        }

    def process_dislike(self, location_id: int, comment: str = "") -> Dict:
        """
        处理不喜欢反馈 → 微降特征权重
        """
        location = get_location_by_id(location_id)
        if not location:
            return {"status": "error", "message": f"未找到ID={location_id}的地点"}

        record_feedback(location_id, "dislike", comment)

        updates = self._apply_feature_learning(location, delta=-0.02)

        return {
            "status": "success",
            "action": "dislike",
            "location": location.get("name_cn", ""),
            "updates": updates,
            "current_weights": get_all_feature_weights(),
            "message": f"已记录不喜欢，下次推荐时会适当调整",
        }

    def _apply_feature_learning(self, location: Dict, delta: float) -> List[str]:
        """
        根据地点特征更新对应权重
        
        策略：以该地点得分最高的特征维度为目标进行权重微调
        同时更新城市/动漫等偏好
        """
        updates = []

        # 找出最高贡献的特征维度
        # (从数据库特征字段推断，因为反馈时没有完整特征计算)
        acc = location.get("accessibility_score", 0.5)
        pop = location.get("popularity_score", 0.5)

        if pop >= acc:
            update_feature_weight("popularity", delta)
            updates.append(f"人气权重 {'+' if delta > 0 else ''}{delta:.2f}")
        else:
            update_feature_weight("accessibility", delta)
            updates.append(f"交通权重 {'+' if delta > 0 else ''}{delta:.2f}")

        # 同时更新传统偏好
        city = location.get("city", "")
        if city:
            update_preference(f"prefer_city_{city}", city, 0.1 if delta > 0 else -0.05)
        anime = location.get("anime_name", "")
        if anime:
            update_preference(f"prefer_anime_{anime}", anime, 0.1 if delta > 0 else -0.05)

        return updates

    def get_learning_status(self) -> Dict:
        stats = get_feedback_stats()
        all_prefs = get_all_preferences()
        weights = get_all_feature_weights()

        profile = {"preferred_cities": [], "preferred_animes": []}
        for pref in all_prefs:
            key = pref["preference_key"]
            val = pref["preference_value"]
            w = pref["weight"]
            if key.startswith("prefer_city_") and w > 1.0:
                profile["preferred_cities"].append(val)
            elif key.startswith("prefer_anime_") and w > 1.0:
                profile["preferred_animes"].append(val)

        return {
            "total_likes": stats.get("like", 0),
            "total_dislikes": stats.get("dislike", 0),
            "total_preferences": len(all_prefs),
            "profile": profile,
            "all_preferences": all_prefs,
            "feature_weights": weights,
        }

    def generate_profile_summary(self) -> str:
        status = self.get_learning_status()
        w = status.get("feature_weights", {})

        lines = []
        lines.append("  ┌─ 偏好画像 ──────────────────────┐")
        lines.append(f"  │ 点赞: {status['total_likes']} | 不喜欢: {status['total_dislikes']}                │")
        lines.append(f"  │ 特征权重:                        │")
        lines.append(f"  │   交通A={w.get('accessibility',0.3):.2f} 季节S={w.get('season',0.2):.2f} 人气P={w.get('popularity',0.5):.2f} │")
        if status["profile"]["preferred_cities"]:
            lines.append(f"  │ 偏好城市: {', '.join(status['profile']['preferred_cities'][:4])}")
        if status["profile"]["preferred_animes"]:
            lines.append(f"  │ 偏好动漫: {', '.join(status['profile']['preferred_animes'][:4])}")
        lines.append("  └──────────────────────────────────┘")
        return "\n".join(lines)

    def reset_all_feedback(self):
        from database.db_manager import get_connection
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM user_feedback")
        cursor.execute("DELETE FROM user_preferences")
        conn.commit()
        conn.close()
        reset_feature_weights()
        return {"status": "success", "message": "所有反馈和特征权重已重置"}
