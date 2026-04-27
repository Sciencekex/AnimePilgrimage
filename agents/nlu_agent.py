"""
Agent 1: 需求解析Agent（学术版）(agents/nlu_agent.py)
========================================================
职责：
1. 接收用户自然语言输入
2. 解析为结构化偏好向量：
   - target_city:     目标城市
   - target_anime:    目标动漫IP
   - query_season:    出行季节偏好
   - preference_tags: 偏好标签（拍照/冷门/低成本/短途）
3. 缺失条件主动追问补全
4. 输出标准化偏好向量供下游Agent使用

感知层：从非结构化自然语言中提取结构化意图
"""

from typing import Dict, List, Optional
from utils.nlp_utils import (
    extract_city, extract_anime, extract_preferences, extract_time,
    is_vague_input
)
from utils.feature_engine import SEASON_ALIASES, get_current_season


class NLUAgent:
    """自然语言需求解析Agent（学术版）"""

    def __init__(self):
        self.agent_name = "需求解析Agent（NLU·学术版）"
        self.current_context: Dict = {}

    def parse(self, user_input: str, previous_context: Optional[Dict] = None) -> Dict:
        """
        解析用户输入 → 标准化偏好向量
        
        输出结构:
        {
            "city": str,           # 目标城市
            "anime": str,          # 目标动漫
            "query_season": str,   # 出行季节（春/夏/秋/冬/全年）
            "preferences": {       # 偏好标签向量
                "photo_spot": bool,
                "quiet_spot": bool,
                "short_trip": bool,
                "crowd_level": str,
                "budget_level": str,
            },
            "is_vague": bool,      # 是否过于模糊
            "missing": list,       # 缺失条件
            "raw_input": str,
        }
        """
        if previous_context:
            for k, v in previous_context.items():
                if k not in self.current_context or not self.current_context.get(k):
                    self.current_context[k] = v

        city = extract_city(user_input) or self.current_context.get("city", "")
        anime = extract_anime(user_input) or self.current_context.get("anime", "")
        prefs = extract_preferences(user_input)
        if self.current_context.get("preferences"):
            prefs = {**self.current_context.get("preferences", {}), **prefs}

        # 季节解析
        time_text = extract_time(user_input)
        query_season = ""
        if time_text:
            # 标准化季节名：夏季→夏, 春季→春 等
            query_season = SEASON_ALIASES.get(time_text, time_text)
        else:
            # 如果用户没指定季节，用当前月份推断
            query_season = self.current_context.get("query_season", get_current_season())

        result = {
            "city": city,
            "anime": anime,
            "query_season": query_season,
            "preferences": prefs,
            "is_vague": is_vague_input(user_input),
            "missing": [],
            "raw_input": user_input,
        }

        missing = self._check_missing(result)
        result["missing"] = missing

        self.current_context = {
            "city": city,
            "anime": anime,
            "query_season": query_season,
            "preferences": prefs,
        }

        return result

    def _check_missing(self, parsed: Dict) -> List[str]:
        missing = []
        if not parsed["city"] and not parsed["anime"]:
            missing.append("您想去哪个城市逛圣地？或者想看哪部动漫的取景地？")
        return missing

    def generate_clarification_questions(self, parsed: Dict) -> List[str]:
        questions = []
        if not parsed["city"] and not parsed["anime"]:
            questions.append("你可以告诉我：想去哪个城市？（如东京、京都、镰仓）或者喜欢哪部动漫？（如你的名字、灌篮高手、孤独摇滚）")
        if not parsed["query_season"]:
            questions.append("打算什么季节去巡礼呢？（春/夏/秋/冬）默认为当前季节")
        return questions

    def reset_context(self):
        self.current_context = {}

    def get_context_summary(self) -> str:
        parts = []
        if self.current_context.get("city"):
            parts.append(f"目标城市：{self.current_context['city']}")
        if self.current_context.get("anime"):
            parts.append(f"动漫IP：{self.current_context['anime']}")
        if self.current_context.get("query_season"):
            parts.append(f"出行季节：{self.current_context['query_season']}")
        if self.current_context.get("preferences"):
            pref_strs = []
            p = self.current_context["preferences"]
            if p.get("photo_spot"): pref_strs.append("拍照打卡")
            if p.get("quiet_spot"): pref_strs.append("小众冷门")
            if pref_strs: parts.append(f"偏好：{', '.join(pref_strs)}")
        return "\n".join(parts) if parts else "（暂无上下文）"
