"""
Agent 3: 个性化行程推荐生成Agent (agents/recommendation_agent.py)
==================================================================
职责：
1. 接收Matching Agent匹配后的地点列表
2. 结合地点特色、名场面、最佳打卡时间、交通信息、游玩贴士
3. 自动生成二次元风格专属巡礼文案
4. 智能编排一日巡礼路线规划

设计思想：
- 文案生成：基于模板 + 数据填充，生成富有感情和动漫氛围的推荐文本
- 路线规划：基于地理位置相近性 + 时间合适性，智能编排巡礼顺序
- 体现Agent「执行」能力——将冷数据转换为可执行的行前方案
"""

from typing import Dict, List
import math


class RecommendationAgent:
    """
    个性化行程推荐生成Agent
    =========================
    执行层：将匹配结果转化为用户可直接使用的巡礼方案
    
    输出两大模块：
    1. 单个地点详细巡礼卡片（二次元风格）
    2. 一日巡礼路线规划（按地理位置编排）
    """

    def __init__(self):
        self.agent_name = "行程推荐Agent（Recommender）"

    def generate_location_card(self, location: Dict) -> str:
        """
        为单个地点生成二次元风格的巡礼卡片
        包含：基本介绍、名场面、交通、贴士等
        """
        name_cn = location.get("name_cn", "未知地点")
        name_jp = location.get("name_jp", "")
        anime_name = location.get("anime_name", "")
        anime_name_jp = location.get("anime_name_jp", "")
        city = location.get("city", "")
        description = location.get("description", "")
        famous_scene = location.get("famous_scene", "")
        best_time = location.get("best_time", "随时都可以哦～")
        transportation = location.get("transportation", "请自行查询交通")
        tips = location.get("tips", "")
        match_level = location.get("match_level", "⭐ 仅供参考")
        match_score = location.get("match_score", 0)

        # 二次元风格装饰
        card = f"""
╔══════════════════════════════════════════════════════════════╗
║  🎌 圣地巡礼 · 打卡卡片                                    ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  ✨ {name_cn}（{name_jp}）                                   
║                                                              ║
║  📺 关联作品：《{anime_name}》（{anime_name_jp}）            
║  📍 所在城市：{city}                                         
║  📊 匹配度：{match_level}（{match_score}分）                 
║                                                              ║
║  ────── 📖 圣地介绍 ──────                                  
║  {self._wrap_text(description, 58)}                           
║                                                              ║
║  ────── 🎬 名场面回顾 ──────                                
║  {self._wrap_text(famous_scene, 58)}                          
║                                                              ║
║  ────── ⏰ 最佳打卡时间 ──────                               
║  {self._wrap_text(best_time, 58)}                             
║                                                              ║
║  ────── 🚃 交通指南 ──────                                   
║  {self._wrap_text(transportation, 58)}                        
║                                                              ║
║  ────── 💡 巡礼小贴士 ──────                                 
║  {self._wrap_text(tips, 58)}                                  
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""
        return card

    def generate_simple_card(self, location: Dict, index: int) -> str:
        """
        生成简洁版地点卡片（用于列表展示）
        """
        name_cn = location.get("name_cn", "")
        anime_name = location.get("anime_name", "")
        city = location.get("city", "")
        match_level = location.get("match_level", "")
        match_score = location.get("match_score", 0)

        return (
            f"  {index}. [{match_level}] {name_cn}\n"
            f"     📺《{anime_name}》| 📍{city} | 匹配度{round(match_score*100)}%"
        )

    def generate_one_day_plan(self, locations: List[Dict], city: str = "") -> str:
        """
        根据匹配结果生成一日巡礼路线规划
        
        设计逻辑：
        1. 选取匹配度最高的3~5个地点
        2. 按城市分组，优先推荐同城地点
        3. 每个地点标注最佳打卡时间
        4. 生成二次元风格的行程描述
        """
        if not locations:
            return "😢 没有找到匹配的巡礼地点，试试换个条件搜索吧～"

        plan_locations = locations[:5]  # 一日游最多推荐5个地点

        # 按城市分组
        city_groups = {}
        for loc in plan_locations:
            c = loc.get("city", "其他")
            if c not in city_groups:
                city_groups[c] = []
            city_groups[c].append(loc)

        plan_lines = []
        plan_lines.append("")
        plan_lines.append("╔══════════════════════════════════════════════════════════════╗")
        plan_lines.append("║  🌸 动漫圣地巡礼 · 一日行程规划 🌸                        ║")
        plan_lines.append("╚══════════════════════════════════════════════════════════════╝")
        plan_lines.append("")

        # 生成行程
        time_slots = ["🌅 上午 (8:00-12:00)", "☀️ 中午 (12:00-14:00)", "🌤️ 下午 (14:00-17:00)", "🌙 傍晚 (17:00-19:00)", "🌟 晚间 (19:00-21:00)"]

        plan_lines.append("  ┌─ 📋 今日巡礼路线概览 ─────────────────────────────────┐")
        plan_lines.append("  │                                                        │")

        location_index = 1
        for city_name, city_locs in city_groups.items():
            plan_lines.append(f"  │  📍 {city_name}（{len(city_locs)}个圣地）                          │")
            for loc in city_locs:
                time_slot = time_slots[min(location_index - 1, len(time_slots) - 1)]
                anime = loc.get("anime_name", "")
                name = loc.get("name_cn", "")
                plan_lines.append(f"  │    {time_slot} → 《{anime}》{name}     │")
                location_index += 1
        plan_lines.append("  │                                                        │")
        plan_lines.append("  └────────────────────────────────────────────────────────┘")
        plan_lines.append("")

        # 详细行程
        plan_lines.append("  ┌─ 🗺️ 详细行程说明 ─────────────────────────────────────┐")
        plan_lines.append("  │                                                        │")

        idx = 1
        for city_name, city_locs in city_groups.items():
            plan_lines.append(f"  │  === 📍 {city_name} ===                                │")
            for loc in city_locs:
                time_slot = time_slots[min(idx - 1, len(time_slots) - 1)]
                name = loc.get("name_cn", "")
                anime = loc.get("anime_name", "")
                transport = loc.get("transportation", "")
                best_time = loc.get("best_time", "")
                tips = loc.get("tips", "")

                plan_lines.append(f"  │                                                        │")
                plan_lines.append(f"  │  第{idx}站 {time_slot}                                  │")
                plan_lines.append(f"  │  🎯 {name}（《{anime}》）                              │")
                plan_lines.append(f"  │  🚃 交通：{self._wrap_text(transport, 50, '  │    ')}")
                plan_lines.append(f"  │  ⏰ 最佳时间：{self._wrap_text(best_time, 50, '  │    ')}")
                plan_lines.append(f"  │  💡 Tips：{self._wrap_text(tips, 50, '  │    ')}")
                idx += 1

        plan_lines.append("  │                                                        │")
        plan_lines.append("  └────────────────────────────────────────────────────────┘")
        plan_lines.append("")

        # 总结语
        plan_lines.append("  ✨ ────── 巡礼小提示 ────── ✨")
        plan_lines.append("  💰 预估花费：约3000-8000日元（交通+餐饮+门票）")
        plan_lines.append("  👟 建议穿舒适的步行鞋，一天巡礼很费腿哦！")
        plan_lines.append("  📸 记得带上相机/手机，每个地点都超好拍！")
        plan_lines.append("  🍵 途中可以品尝当地特色美食，感受动漫中的日常")
        plan_lines.append("")
        plan_lines.append("  ── 祝你巡礼愉快！找到属于你的二次元圣地！(๑•̀ㅂ•́)و✧ ──")
        plan_lines.append("")

        return "\n".join(plan_lines)

    def generate_summary_report(self, locations: List[Dict], structured_query: Dict) -> str:
        """
        生成完整的推荐总结报告
        整合：筛选条件回顾 + 推荐地点列表 + 一日路线 + 个性化寄语
        """
        lines = []
        lines.append("")
        lines.append("=" * 64)
        lines.append("     🌸 动漫圣地巡礼 · 智能推荐报告 🌸")
        lines.append("=" * 64)
        lines.append("")

        # 条件回顾
        city = structured_query.get("city", "不限")
        anime = structured_query.get("anime", "不限")
        time_info = structured_query.get("time", "不限")
        prefs = structured_query.get("preferences", {})

        lines.append("  📋 您的筛选条件：")
        lines.append(f"     城市：{city if city else '不限'}")
        lines.append(f"     动漫：{anime if anime else '不限'}")
        lines.append(f"     时间：{time_info if time_info else '不限'}")
        pref_desc = []
        if prefs.get("photo_spot"):
            pref_desc.append("拍照打卡")
        if prefs.get("quiet_spot"):
            pref_desc.append("小众冷门")
        if prefs.get("crowd_level"):
            pref_desc.append(f"人流量{prefs['crowd_level']}")
        if prefs.get("budget_level"):
            pref_desc.append(f"预算{prefs['budget_level']}")
        lines.append(f"     偏好：{', '.join(pref_desc) if pref_desc else '不限'}")
        lines.append("")

        # 推荐地点列表
        lines.append("  ────── 🎯 推荐地点列表 ──────")
        lines.append("")
        for i, loc in enumerate(locations, 1):
            name = loc.get("name_cn", "")
            anime_n = loc.get("anime_name", "")
            c = loc.get("city", "")
            level = loc.get("match_level", "")
            score = loc.get("match_score", 0)
            lines.append(f"  {i}. {name}")
            lines.append(f"     📺《{anime_n}》| 📍{c} | {level}（{round(score*100)}%）")
            desc = loc.get("description", "")[:80]
            lines.append(f"     📖 {desc}...")
            lines.append("")
        lines.append("")

        # 一日路线
        lines.append(self.generate_one_day_plan(locations, city))
        lines.append("")

        # 个性化寄语
        if anime:
            lines.append(f"  💬 关于《{anime}》的巡礼，每一个取景地都承载着故事中的")
            lines.append(f"     感动与回忆。希望你也能在现实中找到那份二次元的温暖～")
        lines.append("")

        return "\n".join(lines)

    def _wrap_text(self, text: str, width: int, prefix: str = "") -> str:
        """
        将长文本按指定宽度换行
        用于控制卡片输出格式
        """
        if not text:
            return ""
        words = list(text)
        lines = []
        current_line = ""
        for char in words:
            # 中文字符算2个宽度，英文算1个
            char_width = 2 if '\u4e00' <= char <= '\u9fff' or '\u3000' <= char <= '\u303f' or '\uff00' <= char <= '\uffef' else 1
            current_width = sum(2 if '\u4e00' <= c <= '\u9fff' or '\u3000' <= c <= '\u303f' or '\uff00' <= c <= '\uffef' else 1 for c in current_line)
            if current_width + char_width > width:
                lines.append(current_line)
                current_line = char
            else:
                current_line += char
        if current_line:
            lines.append(current_line)
        if len(lines) == 1:
            return lines[0]
        return ("\n" + prefix).join(lines)
