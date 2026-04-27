"""
Agent 1: 自然语言需求解析Agent (agents/nlu_agent.py)
=====================================================
职责：
1. 接收用户口语化自然语言输入
2. 自动提取结构化信息：目标城市、喜欢的动漫IP、出行偏好、出行时间
3. 检测缺失条件，主动简单询问补全
4. 输出结构化需求字典供下游Agent使用

设计思想：基于规则关键词匹配 + 简易NLP词典，纯本地运行
体现Agent「感知」能力——从非结构化自然语言中提取结构化意图
"""

from typing import Dict, List, Optional
from utils.nlp_utils import (
    extract_city, extract_anime, extract_preferences, extract_time,
    is_vague_input, get_missing_conditions
)


class NLUAgent:
    """
    自然语言需求解析Agent
    ======================
    感知层：将用户的自然语言描述转化为结构化需求参数
    
    工作流程：
    1. 接收用户原始输入文本
    2. 调用NLP工具接口提取关键词
    3. 组装结构化需求字典
    4. 如果信息不足，生成追问问题列表
    """

    def __init__(self):
        self.agent_name = "需求解析Agent（NLU）"
        self.current_query = {}  # 当前积累的结构化需求

    def parse(self, user_input: str, previous_context: Optional[Dict] = None) -> Dict:
        """
        解析用户输入，返回结构化需求字典
        
        参数：
            user_input: 用户原始输入文本
            previous_context: 之前积累的上下文（用于多轮对话补全）
        
        返回：结构化需求字典
            {
                "city": str,           # 目标城市
                "anime": str,          # 喜欢的动漫IP
                "preferences": dict,   # 偏好标签
                "time": str,           # 出行时间
                "is_vague": bool,      # 是否过于模糊
                "missing": list,       # 缺失条件列表
                "raw_input": str       # 原始输入
            }
        """
        # 如果之前有上下文，先合并
        if previous_context:
            for key in previous_context:
                if key not in self.current_query or not self.current_query.get(key):
                    self.current_query[key] = previous_context[key]

        # 从文本中提取各类信息
        city = extract_city(user_input) or self.current_query.get("city", "")
        anime = extract_anime(user_input) or self.current_query.get("anime", "")
        prefs = extract_preferences(user_input)
        if self.current_query.get("preferences"):
            prefs = {**self.current_query.get("preferences", {}), **prefs}
        time_info = extract_time(user_input) or self.current_query.get("time", "")

        # 构建结构化结果
        result = {
            "city": city,
            "anime": anime,
            "preferences": prefs,
            "time": time_info,
            "is_vague": is_vague_input(user_input),
            "missing": [],
            "raw_input": user_input,
        }

        # 检查缺失条件（综合当前上下文）
        missing = self._check_missing(result)
        result["missing"] = missing

        # 更新内部上下文
        self.current_query = {
            "city": city,
            "anime": anime,
            "preferences": prefs,
            "time": time_info,
        }

        return result

    def _check_missing(self, parsed: Dict) -> List[str]:
        """
        检查已解析结果中还缺少哪些关键信息
        返回缺失条件的中文描述列表
        """
        missing = []

        if not parsed["city"] and not parsed["anime"]:
            missing.append("您想去哪个城市逛圣地？或者想看哪部动漫的取景地？")

        if not parsed["preferences"]:
            # 偏好不是必须的，但可以提醒
            pass

        return missing

    def generate_clarification_questions(self, parsed: Dict) -> List[str]:
        """
        根据缺失信息生成追问问题
        用于引导用户补充不足的信息
        """
        questions = []

        if not parsed["city"] and not parsed["anime"]:
            questions.append("你可以告诉我：想去哪个城市？（如东京、京都、镰仓）或者喜欢哪部动漫？（如你的名字、灌篮高手、孤独摇滚）")

        if not parsed["preferences"]:
            questions.append("有什么特别偏好吗？比如：喜欢拍照打卡 / 想去人少冷门的地方 / 偏好低成本穷游")

        if not parsed["time"]:
            questions.append("打算什么季节去巡礼呢？（春/夏/秋/冬）")

        return questions

    def reset_context(self):
        """重置对话上下文（开始新一轮推荐时调用）"""
        self.current_query = {}

    def get_context_summary(self) -> str:
        """获取当前上下文的可读摘要"""
        parts = []
        if self.current_query.get("city"):
            parts.append(f"📍目标城市：{self.current_query['city']}")
        if self.current_query.get("anime"):
            parts.append(f"🎬动漫IP：{self.current_query['anime']}")
        if self.current_query.get("time"):
            parts.append(f"🕐出行时间：{self.current_query['time']}")
        if self.current_query.get("preferences"):
            pref_strs = []
            prefs = self.current_query["preferences"]
            if prefs.get("photo_spot"):
                pref_strs.append("拍照打卡")
            if prefs.get("quiet_spot"):
                pref_strs.append("小众冷门")
            if prefs.get("short_trip"):
                pref_strs.append("短途")
            if prefs.get("budget_level"):
                pref_strs.append(f"预算{prefs['budget_level']}")
            if prefs.get("crowd_level"):
                pref_strs.append(f"人流量{prefs['crowd_level']}")
            if pref_strs:
                parts.append(f"🏷️偏好：{', '.join(pref_strs)}")
        return "\n".join(parts) if parts else "（暂无上下文信息）"
