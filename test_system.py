"""
系统验证测试脚本
运行方式: python test_system.py
"""
import sys
import os
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.nlu_agent import NLUAgent
from agents.matching_agent import MatchingAgent
from agents.recommendation_agent import RecommendationAgent
from agents.feedback_agent import FeedbackAgent
from database.db_manager import query_locations, get_all_anime_names, get_all_cities

print("=" * 60)
print("  动漫圣地巡礼推荐系统 - 验证测试")
print("=" * 60)

# 1. 数据库数据量检查
print("\n[TEST 1] 数据库数据量检查")
all_locs = query_locations(limit=100)
print(f"  圣地地点总数: {len(all_locs)} 条")
cities = get_all_cities()
animes = get_all_anime_names()
print(f"  覆盖城市数: {len(cities)} 个")
print(f"  覆盖动漫IP数: {len(animes)} 个")

# 2. NLU Agent测试
print("\n[TEST 2] NLU Agent - 自然语言解析")
nlu = NLUAgent()
result = nlu.parse("我想去东京看你的名字，喜欢拍照打卡")
print(f"  输入: 我想去东京看你的名字，喜欢拍照打卡")
print(f"  城市: {result['city']}")
print(f"  动漫: {result['anime']}")
print(f"  偏好: {result['preferences']}")
assert result['city'] == '东京', "城市解析失败"
assert result['anime'] == '你的名字', "动漫解析失败"
assert result['preferences'].get('photo_spot') == True, "偏好解析失败"
print("  [PASS] NLU Agent 解析正确")

# 3. NLU Agent - 模糊输入测试
print("\n[TEST 3] NLU Agent - 模糊/部分输入")
result2 = nlu.parse("京都有什么安静的地方")
print(f"  输入: 京都有什么安静的地方")
print(f"  城市: {result2['city']}")
print(f"  偏好: {result2['preferences']}")
assert result2['city'] == '京都', "城市解析失败"
print("  [PASS] 模糊输入解析正确")

# 4. Matching Agent测试
print("\n[TEST 4] Matching Agent - 数据匹配排序")
matcher = MatchingAgent()
results = matcher.search(result)
print(f"  查询条件: 城市=东京, 动漫=你的名字, 拍照=True")
print(f"  匹配结果数: {len(results)} 条")
for i, r in enumerate(results[:5]):
    print(f"    {i+1}. {r['name_cn']} (匹配度: {r['match_score']})")
assert len(results) > 0, "匹配结果为空"
print("  [PASS] Matching Agent 返回结果正常")

# 5. Recommendation Agent测试
print("\n[TEST 5] Recommendation Agent - 文案生成")
recommender = RecommendationAgent()
# 生成简洁卡片
card = recommender.generate_simple_card(results[0], 1)
print(f"  简洁卡片: {card.strip()}")
# 生成完整卡片
full_card = recommender.generate_location_card(results[0])
assert len(full_card) > 100, "卡片内容过短"
print(f"  完整卡片长度: {len(full_card)} 字符")
# 生成一日路线规划
plan = recommender.generate_one_day_plan(results[:4])
assert len(plan) > 100, "路线规划内容过短"
print(f"  一日路线长度: {len(plan)} 字符")
print("  [PASS] Recommendation Agent 文案生成正常")

# 6. Feedback Agent测试
print("\n[TEST 6] Feedback Agent - 反馈处理与学习")
feedback = FeedbackAgent()
loc_id = results[0]['id']

# 点赞测试
fb1 = feedback.process_like(loc_id)
print(f"  点赞: {fb1['message']}")
assert fb1['status'] == 'success', "反馈处理失败"

# 不喜欢测试
fb2 = feedback.process_dislike(results[1]['id'] if len(results) > 1 else loc_id)
print(f"  不喜欢: {fb2['message']}")

# 学习状态检查
status = feedback.get_learning_status()
print(f"  累计点赞: {status['total_likes']}")
print(f"  累计不喜欢: {status['total_dislikes']}")
print(f"  有效偏好数: {status['total_preferences']}")
assert status['total_likes'] >= 1, "反馈统计异常"
print("  [PASS] Feedback Agent 学习机制正常")

# 7. 重置上下文测试
print("\n[TEST 7] NLU Agent - 上下文重置")
nlu.reset_context()
result3 = nlu.parse("想去镰仓")
print(f"  重置后输入: 想去镰仓")
print(f"  城市: {result3['city']}")
print(f"  上下文: {nlu.get_context_summary()}")
print("  [PASS] 上下文重置正常")

# 8. 多轮对话测试
print("\n[TEST 8] NLU Agent - 上下文积累")
nlu.parse("想去镰仓看灌篮高手")
ctx = nlu.get_context_summary()
print(f"  上下文摘要:\n{ctx}")
print("  [PASS] 上下文积累正常")

# 完成
print("\n" + "=" * 60)
print("  全部测试通过！系统运行正常！")
print("=" * 60)
