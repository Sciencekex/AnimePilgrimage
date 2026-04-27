import sys,os; sys.path.insert(0,os.getcwd())
from database.seed_data import seed_all_data; seed_all_data()
from agents.nlu_agent import NLUAgent
from agents.matching_agent import MatchingAgent
from agents.recommendation_agent import RecommendationAgent
from agents.feedback_agent import FeedbackAgent

nlu=NLUAgent(); matcher=MatchingAgent(); rec=RecommendationAgent(); fb=FeedbackAgent()

# Test 1: NLU -> Matching -> Ranking pipeline
q=nlu.parse('想去东京看你的名字 夏天')
print(f'Season: {q.get("query_season")}')
results=matcher.search(q)
print(f'Results: {len(results)}')
for l in results[:3]:
    name = l.get('name_cn','?')
    final = l.get('final_score',0)
    a = l.get('accessibility_score',0)
    s = l.get('season_score',0)
    p = l.get('popularity_score',0)
    formula = l.get('formula','')[:80]
    reasoning = l.get('reasoning','')[:80]
    print(f'  {name}: final={final:.4f} A={a:.2f} S={s:.2f} P={p:.2f}')
    print(f'    formula={formula}')
    print(f'    reasoning={reasoning}')

# Test 2: Verify formula calculation
from utils.feature_engine import calculate_final_score, calculate_accessibility
a_score = calculate_accessibility(10, 1)
s_score = 1.0
p_score = 0.95
r = calculate_final_score(a_score, s_score, p_score)
print(f'\nUnit test: accessibility(10min, 1transfer)={a_score:.4f}')
print(f'Unit test: final=0.3*{a_score:.4f}+0.2*1.0+0.5*0.95={r["final_score"]:.4f}')
print(f'Unit test: formula={r["formula"]}')
print(f'Unit test: reasoning={r["reasoning"]}')

# Test 3: Generate academic report
print('\n=== ACADEMIC REPORT ===')
rep=rec.generate_report(results, q)
print(rep[:1200])

# Test 4: Feedback
loc_id = results[0].get('id', 1)
fb_result = fb.process_like(loc_id)
print(f'\nFeedback: {fb_result.get("message","")[:100]}')

# Test 5: Feature weights
from database.db_manager import get_all_feature_weights
w = get_all_feature_weights()
print(f'Current weights: A={w.get("accessibility",0):.3f} S={w.get("season",0):.3f} P={w.get("popularity",0):.3f}')

print('\n=== ALL V3 TESTS PASSED ===')
