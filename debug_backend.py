"""Debug backend pipeline"""
import sys,os,io,traceback
sys.path.insert(0,os.getcwd())
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
sys.stderr=io.TextIOWrapper(sys.stderr.buffer,encoding='utf-8',errors='replace')

try:
    from database.db_manager import init_database, clear_all_data
    init_database()
    print('1. DB init OK')
    
    from database.seed_data import seed_all_data
    seed_all_data()
    print('2. Seed data OK')
    
    from agents.nlu_agent import NLUAgent
    from agents.matching_agent import MatchingAgent
    from agents.recommendation_agent import RecommendationAgent
    
    nlu = NLUAgent()
    matcher = MatchingAgent()
    rec = RecommendationAgent()
    print('3. Agents created')
    
    q = nlu.parse('想去东京')
    print(f'4. NLU parsed: city={q["city"]}, anime={q["anime"]}, season={q["query_season"]}')
    
    r = matcher.search(q, enable_remote=False)
    print(f'5. Matcher results: {len(r)}')
    
    if r:
        loc = r[0]
        print(f'   First: {loc.get("name_cn","?")} final={loc.get("final_score","MISSING")}')
        print(f'   Keys: {sorted(loc.keys())}')
    
    report = rec.generate_report(r, q)
    print(f'6. Report: {len(report)} chars')
    
    # Test what app.py does for location cards
    loc = r[0]
    card = {
        "id": loc.get("id"), "index": 1,
        "name_cn": loc.get("name_cn", ""), "name_jp": loc.get("name_jp", ""),
        "anime_name": loc.get("anime_name", ""),
        "city": loc.get("city", ""), "region": loc.get("region", ""),
        "description": loc.get("description", ""),
        "final_score": loc.get("final_score", 0),
        "accessibility_score": loc.get("accessibility_score", 0),
        "season_score": loc.get("season_score", 0),
        "popularity_score": loc.get("popularity_score", 0),
        "formula": loc.get("formula", ""),
        "reasoning": loc.get("reasoning", ""),
        "_source": loc.get("_source", "local"),
        "_source_label": loc.get("_source_label", ""),
        "image": loc.get("image", ""), "cover": loc.get("cover", ""),
        "origin": loc.get("origin", ""), "originURL": loc.get("originURL", ""),
    }
    print(f'7. Card serialization OK: {len(card)} keys')
    
    import json
    json.dumps(card, ensure_ascii=False)
    print('8. JSON serialization OK')
    
    print('\n=== ALL CHECKS PASSED ===')
    
except Exception as e:
    traceback.print_exc()
    print(f'ERROR: {e}')
