"""
简易版动漫圣地巡礼推荐系统 - 主程序入口 (main.py)
==================================================
多AI Agent协同调度中心

四个Agent协作流程：
  Agent1 (NLU)       →  感知层：解析用户自然语言需求
      ↓
  Agent2 (Matcher)   →  决策层：数据库多条件匹配排序
      ↓
  Agent3 (Recommender)→  执行层：生成巡礼文案与路线
      ↓
  Agent4 (Feedback)  →  学习层：用户反馈+权重迭代

运行方式：
  python main.py

首次运行自动初始化数据库和种子数据
"""

import sys
import os
import io

# Windows控制台UTF-8编码兼容处理
if sys.platform == "win32":
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except (AttributeError, OSError):
        pass

# 将项目根目录加入Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.seed_data import seed_all_data
from database.db_manager import init_database, query_locations, get_location_by_id
from agents.nlu_agent import NLUAgent
from agents.matching_agent import MatchingAgent
from agents.recommendation_agent import RecommendationAgent
from agents.feedback_agent import FeedbackAgent


class AnimePilgrimageSystem:
    """
    动漫圣地巡礼推荐系统 - 主控制器
    =================================
    负责四个AI Agent的生命周期管理和串联调度
    """

    def __init__(self):
        self.nlu_agent = NLUAgent()
        self.matching_agent = MatchingAgent()
        self.recommend_agent = RecommendationAgent()
        self.feedback_agent = FeedbackAgent()
        self.last_results = []  # 缓存最近一次推荐结果

    def initialize(self):
        """首次运行初始化：建库 + 种子数据"""
        print("\n🔧 正在初始化系统...")
        try:
            seed_all_data()
            print("✅ 数据库初始化完成！")
        except Exception as e:
            print(f"⚠️ 数据库初始化遇到问题: {e}")
            print("   尝试重新创建数据库...")
            init_database()

    def run_recommend_pipeline(self, user_input: str) -> list:
        """
        完整的推荐流水线：
        Agent1 → Agent2 → Agent3
        
        返回：匹配的地点列表
        """
        # ---- Agent1: 需求解析 ----
        print("\n🔍 [Agent1·需求解析] 正在理解你的需求...")
        structured_query = self.nlu_agent.parse(user_input)

        # 检查是否有缺失条件
        missing = structured_query.get("missing", [])
        if missing:
            print("\n⚠️ 信息不够完整，让我帮你补充一下：")
            for q in missing:
                print(f"   ❓ {q}")
            questions = self.nlu_agent.generate_clarification_questions(structured_query)
            if questions:
                print("\n💡 你可以这样描述：")
                for q in questions:
                    print(f"   → {q}")
            # 即使信息不全也尝试推荐
            if not structured_query.get("city") and not structured_query.get("anime"):
                print("\n📢 信息太少啦！让我为你随机推荐几个热门圣地吧～\n")

        # 显示解析结果
        summary = self.nlu_agent.get_context_summary()
        if summary.strip() and "(暂无上下文信息)" not in summary:
            print(f"\n📋 解析结果：\n{summary}")

        # ---- Agent2: 数据匹配 ----
        print("\n🔎 [Agent2·数据匹配] 正在检索匹配的圣地...")
        results = self.matching_agent.search(structured_query)

        if not results:
            print("\n😢 没有找到完全匹配的圣地。尝试放宽条件...")
            # 无条件下查询
            fallback_query = {"city": "", "anime": "", "preferences": {}, "time": ""}
            results = self.matching_agent.search(fallback_query, limit=5)
            if results:
                print("📢 为你推荐以下几个热门圣地：")

        self.last_results = results

        # ---- Agent3: 文案生成 ----
        if results:
            print(f"\n✨ [Agent3·行程推荐] 找到 {len(results)} 个匹配圣地，正在生成推荐方案...")
            # 生成总结报告
            report = self.recommend_agent.generate_summary_report(results, structured_query)
            print(report)
        else:
            print("\n😢 数据库似乎还没有数据，请先运行初始化。")

        return results

    def show_location_detail(self, index: int):
        """展示单个地点的详细信息卡片"""
        if not self.last_results:
            print("⚠️ 请先进行一次推荐搜索！")
            return

        if index < 1 or index > len(self.last_results):
            print(f"⚠️ 序号超出范围，请输入1~{len(self.last_results)}之间的数字")
            return

        location = self.last_results[index - 1]
        card = self.recommend_agent.generate_location_card(location)
        print(card)

    def handle_feedback(self, action: str, index: int):
        """处理用户反馈"""
        if not self.last_results:
            print("⚠️ 请先进行一次推荐搜索！")
            return

        if index < 1 or index > len(self.last_results):
            print(f"⚠️ 序号超出范围，请输入1~{len(self.last_results)}之间的数字")
            return

        location = self.last_results[index - 1]
        location_id = location.get("id", 0)

        if action == "like":
            result = self.feedback_agent.process_like(location_id)
            print(f"\n❤️ {result['message']}")
        elif action == "dislike":
            result = self.feedback_agent.process_dislike(location_id)
            print(f"\n💔 {result['message']}")

        if result.get("updates"):
            print("📊 权重更新：")
            for u in result["updates"]:
                print(f"   ↳ {u}")

    def show_preferences(self):
        """展示用户偏好画像"""
        summary = self.feedback_agent.generate_profile_summary()
        print(summary)

    def show_all_locations(self):
        """展示数据库中所有地点（简单列表）"""
        results = query_locations(limit=100)
        if not results:
            print("⚠️ 数据库中没有数据，请先初始化。")
            return

        print(f"\n📚 数据库中共有 {len(results)} 个动漫圣地：\n")
        for i, loc in enumerate(results, 1):
            print(f"  {i:2d}. [{loc.get('region', '')}] {loc.get('name_cn', '')} — 《{loc.get('anime_name', '')}》（{loc.get('city', '')}）")
        print()

    def reset_context(self):
        """重置对话上下文"""
        self.nlu_agent.reset_context()
        self.last_results = []
        print("🔄 对话上下文已重置，可以开始新的搜索！")

    def show_help(self):
        """显示帮助信息"""
        help_text = """
╔══════════════════════════════════════════════════════════════════╗
║                  🌸 系统使用帮助 🌸                             ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                ║
║  📝 推荐搜索：直接输入自然语言描述你的需求                      ║
║     示例：                                                     ║
║     · 我想去东京看你的名字的圣地，喜欢拍照                      ║
║     · 京都 安静一点的地方 不要太挤                              ║
║     · 推荐一些镰仓的灌篮高手巡礼地                              ║
║     · 小众冷门的动漫圣地                                        ║
║                                                                ║
║  📌 快捷命令：                                                 ║
║     /detail <序号>  - 查看某个地点的详细信息                    ║
║     /like <序号>    - 点赞某个推荐地点                          ║
║     /dislike <序号> - 不喜欢某个推荐地点                        ║
║     /list           - 查看数据库中所有圣地                      ║
║     /pref           - 查看你的偏好画像                          ║
║     /options        - 查看可用的城市和动漫列表                  ║
║     /reset          - 重置对话上下文                            ║
║     /help           - 显示此帮助                                ║
║     /quit           - 退出系统                                  ║
║                                                                ║
║  🤖 AI Agent协作流程：                                         ║
║     NLU解析 → 数据匹配 → 行程推荐 → 反馈学习                   ║
║                                                                ║
╚══════════════════════════════════════════════════════════════════╝
"""
        print(help_text)

    def show_options(self):
        """显示可用的城市和动漫列表"""
        options = self.matching_agent.get_available_options()
        print("\n📋 可用的筛选选项：")
        print(f"\n  🏙️ 城市（{len(options['cities'])}个）：")
        print(f"     {', '.join(options['cities'])}")
        print(f"\n  🎬 动漫IP（{len(options['animes'])}个）：")
        print(f"     {', '.join(options['animes'])}")
        print(f"\n  🗾 地区（{len(options['regions'])}个）：")
        print(f"     {', '.join(options['regions'])}")
        print()


def print_banner():
    """打印系统Banner"""
    banner = r"""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║   🌸  简易版动漫圣地巡礼推荐系统  🌸                         ║
    ║   Anime Pilgrimage Recommendation System                 ║
    ║                                                          ║
    ║   🤖 四角色协同AI Agent架构                                ║
    ║   NLU解析 → 数据匹配 → 行程推荐 → 反馈学习                    ║
    ║                                                          ║
    ║   输入 /help 查看使用帮助                                   ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
"""
    print(banner)


def main():
    """主程序入口"""
    print_banner()

    # 初始化系统
    system = AnimePilgrimageSystem()
    system.initialize()

    # 主循环
    print("\n✨ 准备好了吗？告诉我你想去哪里巡礼吧！")
    print("   （输入 /help 查看使用帮助，/quit 退出）\n")

    while True:
        try:
            user_input = input("🎌 你：").strip()

            if not user_input:
                continue

            # ---- 处理快捷命令 ----
            if user_input.startswith("/"):
                parts = user_input.split()
                cmd = parts[0].lower()

                if cmd == "/quit" or cmd == "/exit":
                    print("\n👋 感谢使用动漫圣地巡礼推荐系统！")
                    print("   祝你未来的巡礼之旅充满惊喜与感动～ (◕‿◕✿)\n")
                    break

                elif cmd == "/help":
                    system.show_help()

                elif cmd == "/list":
                    system.show_all_locations()

                elif cmd == "/pref":
                    system.show_preferences()

                elif cmd == "/options":
                    system.show_options()

                elif cmd == "/reset":
                    system.reset_context()

                elif cmd == "/detail":
                    try:
                        index = int(parts[1]) if len(parts) > 1 else 0
                        system.show_location_detail(index)
                    except (ValueError, IndexError):
                        print("⚠️ 用法：/detail <序号>，例如 /detail 1")

                elif cmd == "/like":
                    try:
                        index = int(parts[1]) if len(parts) > 1 else 0
                        system.handle_feedback("like", index)
                    except (ValueError, IndexError):
                        print("⚠️ 用法：/like <序号>，例如 /like 1")

                elif cmd == "/dislike":
                    try:
                        index = int(parts[1]) if len(parts) > 1 else 0
                        system.handle_feedback("dislike", index)
                    except (ValueError, IndexError):
                        print("⚠️ 用法：/dislike <序号>，例如 /dislike 2")

                else:
                    print(f"⚠️ 未知命令：{cmd}，输入 /help 查看可用命令")

            else:
                # ---- 正常推荐流程 ----
                results = system.run_recommend_pipeline(user_input)
                if results:
                    print("\n💡 提示：")
                    print("   · 输入 /detail 1 查看第1个地点的详细信息")
                    print("   · 输入 /like 1 点赞推荐结果（帮助系统学习你的偏好）")
                    print("   · 输入 /pref 查看你的偏好画像")
                    print("   · 继续输入新的需求开始新一轮推荐")

        except KeyboardInterrupt:
            print("\n\n👋 再见！祝你巡礼愉快～\n")
            break
        except Exception as e:
            print(f"\n⚠️ 出错了：{e}")
            print("   输入 /help 查看帮助，或重新输入试试～")


if __name__ == "__main__":
    main()
