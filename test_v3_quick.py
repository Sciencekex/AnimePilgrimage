import sys,os; sys.path.insert(0,os.getcwd())
with open('v3_test_log.txt','w',encoding='utf-8') as log:
    log.write('Starting...\n')
    from database.db_manager import init_database
    init_database()
    log.write('DB init OK\n')
    from utils.feature_engine import calculate_final_score, calculate_accessibility
    a = calculate_accessibility(10, 1)
    r = calculate_final_score(a, 1.0, 0.95)
    log.write(f'Formula test: {r["formula"]}\n')
    log.write(f'Final score: {r["final_score"]}\n')
    log.write(f'Reasoning: {r["reasoning"]}\n')
    from database.seed_data import seed_all_data
    seed_all_data()
    log.write('Seed OK\n')
    from agents.nlu_agent import NLUAgent
    from agents.matching_agent import MatchingAgent
    from agents.recommendation_agent import RecommendationAgent
    nlu=NLUAgent(); matcher=MatchingAgent(); rec=RecommendationAgent()
    q=nlu.parse('想去东京看你的名字 夏天')
    log.write(f'Season={q["query_season"]}\n')
    results=matcher.search(q, enable_remote=False)
    log.write(f'Results={len(results)}\n')
    for l in results[:3]:
        log.write(f'  {l["name_cn"]}: final={l["final_score"]:.4f} A={l["accessibility_score"]:.2f} S={l["season_score"]:.2f} P={l["popularity_score"]:.2f}\n')
    from database.db_manager import get_all_feature_weights
    w = get_all_feature_weights()
    log.write(f'Weights: A={w["accessibility"]:.2f} S={w["season"]:.2f} P={w["popularity"]:.2f}\n')
    log.write('ALL TESTS PASSED\n')
print('Done - see v3_test_log.txt')
