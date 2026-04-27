"""
Flask REST API 后端服务器 (backend/app.py)
==========================================
将现有四Agent推荐系统封装为RESTful API接口
供Vue3前端调用

启动方式: python backend/app.py
默认端口: 5000
"""

import sys
import os
import io

# Windows控制台UTF-8编码兼容
if sys.platform == "win32":
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except (AttributeError, OSError):
        pass

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from agents.nlu_agent import NLUAgent
from agents.matching_agent import MatchingAgent
from agents.recommendation_agent import RecommendationAgent
from agents.feedback_agent import FeedbackAgent
from database.db_manager import query_locations, get_location_by_id, get_all_cities, get_all_anime_names, get_all_regions
from database.seed_data import seed_all_data
from utils.anitabi_client import get_anitabi_client

# ---- Flask应用初始化 ----
app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# ---- Agent单例 ----
nlu_agent = NLUAgent()
matching_agent = MatchingAgent()
recommend_agent = RecommendationAgent()
feedback_agent = FeedbackAgent()

# 缓存最近一次推荐结果（用于前端查看详情和反馈）
last_results_cache = []


def init_on_startup():
    """启动时确保数据库已初始化（兼容旧版本schema升级）"""
    try:
        seed_all_data()
    except Exception as e:
        print(f"[WARN] 数据库初始化异常，尝试重建: {e}")
        import os as _os
        db_path = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "data", "anime_pilgrimage.db")
        if _os.path.exists(db_path):
            _os.remove(db_path)
            print("[INFO] 旧数据库已删除，重新创建...")
        try:
            seed_all_data()
            print("[INFO] 数据库重建成功")
        except Exception as e2:
            print(f"[FATAL] 数据库重建失败: {e2}")


# ====================== 页面路由 ======================

@app.route('/')
def index():
    """返回Vue3前端主页面"""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/<path:path>')
def static_files(path):
    """返回静态资源"""
    return send_from_directory(app.static_folder, path)


# ====================== 业务API接口 ======================

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({"status": "ok", "agents": ["NLU", "Matcher", "Recommender", "Feedback"]})


@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    """
    推荐接口
    接收前端自然语言输入，返回完整推荐报告
    """
    global last_results_cache

    data = request.get_json(silent=True) or {}
    user_input = data.get('query', '').strip()

    if not user_input:
        return jsonify({"error": "请输入你的巡礼需求"}), 400

    # ---- Agent1: 需求解析 ----
    structured_query = nlu_agent.parse(user_input)
    missing = structured_query.get('missing', [])
    clarifications = nlu_agent.generate_clarification_questions(structured_query)

    # ---- Agent2: 数据匹配 ----
    results = matching_agent.search(structured_query)

    # 兜底：如果没有结果
    if not results:
        fallback_query = {"city": "", "anime": "", "preferences": {}, "time": ""}
        results = matching_agent.search(fallback_query, limit=5)

    last_results_cache = results

    # ---- Agent3: 行程推荐 + 学术报告 ----
    academic_report = recommend_agent.generate_report(results, structured_query)
    
    # 生成每个地点的卡片数据 + 特征得分
    location_cards = []
    for i, loc in enumerate(results):
        location_cards.append({
            "id": loc.get("id"),
            "index": i + 1,
            "name_cn": loc.get("name_cn", ""),
            "name_jp": loc.get("name_jp", ""),
            "anime_name": loc.get("anime_name", ""),
            "anime_name_jp": loc.get("anime_name_jp", ""),
            "city": loc.get("city", ""),
            "region": loc.get("region", ""),
            "match_score": loc.get("match_score", 0),
            "match_level": loc.get("match_level", ""),
            "description": loc.get("description", ""),
            "famous_scene": loc.get("famous_scene", ""),
            "best_time": loc.get("best_time", ""),
            "transportation": loc.get("transportation", ""),
            "tips": loc.get("tips", ""),
            "photo_spot": bool(loc.get("photo_spot")),
            "quiet_spot": bool(loc.get("quiet_spot")),
            "crowd_level": loc.get("crowd_level", "中等"),
            "budget_level": loc.get("budget_level", "中等"),
            "latitude": loc.get("latitude"),
            "longitude": loc.get("longitude"),
            # ---- 多源融合新增字段 ----
            "_source": loc.get("_source", "local"),
            "_source_label": loc.get("_source_label", "本地数据库"),
            "image": loc.get("image", ""),
            "cover": loc.get("cover", ""),
            "origin": loc.get("origin", ""),
            "originURL": loc.get("originURL", ""),
            "_bangumi_id": loc.get("_bangumi_id"),
            # ---- 学术特征得分（v3 多源数据融合加权推荐算法）----
            "final_score": loc.get("final_score", 0),
            "accessibility_score": loc.get("accessibility_score", 0),
            "season_score": loc.get("season_score", 0),
            "popularity_score": loc.get("popularity_score", 0),
            "formula": loc.get("formula", ""),
            "reasoning": loc.get("reasoning", ""),
        })

    # 上下文摘要
    context_summary = nlu_agent.get_context_summary()
    
    # 当前特征权重
    from database.db_manager import get_all_feature_weights
    current_weights = get_all_feature_weights()

    return jsonify({
        "query": user_input,
        "parsed": {
            "city": structured_query.get("city", ""),
            "anime": structured_query.get("anime", ""),
            "query_season": structured_query.get("query_season", ""),
            "preferences": structured_query.get("preferences", {}),
        },
        "missing": missing,
        "clarifications": clarifications,
        "locations": location_cards,
        "total": len(location_cards),
        "academic_report": academic_report,
        "feature_weights": current_weights,
        "context_summary": context_summary,
    })


@app.route('/api/locations', methods=['GET'])
def api_locations():
    """获取全部圣地列表（支持筛选）"""
    city = request.args.get('city', '')
    anime = request.args.get('anime', '')
    limit = int(request.args.get('limit', 50))

    results = query_locations(city=city, anime_name=anime, limit=limit)
    return jsonify({
        "total": len(results),
        "locations": [dict(r) for r in results]
    })


@app.route('/api/locations/<int:location_id>', methods=['GET'])
def api_location_detail(location_id):
    """获取单个地点详细信息"""
    location = get_location_by_id(location_id)
    if not location:
        return jsonify({"error": "地点不存在"}), 404

    # 使用推荐Agent生成完整卡片
    card = recommend_agent.generate_location_card(location)

    return jsonify({
        "location": dict(location),
        "card": card
    })


@app.route('/api/feedback', methods=['POST'])
def api_feedback():
    """用户反馈接口（点赞/不喜欢）"""
    data = request.get_json(silent=True) or {}
    location_id = data.get('location_id', 0)
    action = data.get('action', 'like')

    if not location_id:
        return jsonify({"error": "请指定地点ID"}), 400

    if action == 'like':
        result = feedback_agent.process_like(location_id)
    elif action == 'dislike':
        result = feedback_agent.process_dislike(location_id)
    else:
        return jsonify({"error": "action只能是like或dislike"}), 400

    # 获取更新后的偏好画像
    prefs = feedback_agent.get_learning_status()

    return jsonify({
        **result,
        "updated_preferences": prefs
    })


@app.route('/api/preferences', methods=['GET'])
def api_preferences():
    """获取用户偏好画像"""
    status = feedback_agent.get_learning_status()
    summary = feedback_agent.generate_profile_summary()

    return jsonify({
        "stats": {
            "total_likes": status["total_likes"],
            "total_dislikes": status["total_dislikes"],
            "total_preferences": status["total_preferences"],
        },
        "profile": status["profile"],
        "all_preferences": status["all_preferences"],
        "summary_text": summary,
    })


@app.route('/api/options', methods=['GET'])
def api_options():
    """获取所有可用的筛选选项（含远程数据源统计）"""
    options = matching_agent.get_available_options(include_remote=True)
    return jsonify(options)


# ====================== anitabi.cn 多源数据接口 ======================

@app.route('/api/anitabi/search', methods=['POST'])
def api_anitabi_search():
    """搜索anitabi动漫"""
    data = request.get_json(silent=True) or {}
    keyword = data.get('keyword', '').strip()
    if not keyword:
        return jsonify({"error": "请提供搜索关键词"}), 400
    results = matching_agent.search_anitabi_anime(keyword, limit=10)
    return jsonify({"keyword": keyword, "results": results, "total": len(results)})


@app.route('/api/anitabi/points/<int:bangumi_id>', methods=['GET'])
def api_anitabi_points(bangumi_id):
    """获取指定动漫的所有anitabi取景地点（含截图）"""
    points = matching_agent.get_anitabi_points(bangumi_id)
    return jsonify({
        "bangumi_id": bangumi_id,
        "points": points,
        "total": len(points)
    })


@app.route('/api/anitabi/stats', methods=['GET'])
def api_anitabi_stats():
    """获取anitabi数据源统计"""
    stats = matching_agent.get_anitabi_stats()
    return jsonify(stats)


@app.route('/api/anitabi/cache', methods=['POST'])
def api_anitabi_refresh():
    """强制刷新anitabi索引缓存"""
    try:
        client = get_anitabi_client()
        client.force_refresh_index()
        stats = client.get_index_stats()
        return jsonify({"status": "success", "message": "缓存刷新成功", "stats": stats})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/reset', methods=['POST'])
def api_reset():
    """重置对话上下文"""
    global last_results_cache
    nlu_agent.reset_context()
    last_results_cache = []
    return jsonify({"status": "ok", "message": "上下文已重置"})


# ====================== 错误处理 ======================

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "接口不存在"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "服务器内部错误，请重试"}), 500


# ====================== 启动入口 ======================

if __name__ == '__main__':
    print("\n" + "=" * 56)
    print("  🌸 动漫圣地巡礼推荐系统 - Web版服务器")
    print("  API地址: http://localhost:5000")
    print("  前端页面: http://localhost:5000")
    print("=" * 56 + "\n")

    init_on_startup()
    app.run(host='0.0.0.0', port=5000, debug=False)
