"""v3 Academic algorithm verification"""
import urllib.request, json

API = 'http://127.0.0.1:5000'

def post_json(url, body):
    data = json.dumps(body).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())

def get_json(url):
    return json.loads(urllib.request.urlopen(url, timeout=60).read())

results = []

# Test 1: Health
d = get_json(f'{API}/api/health')
results.append(f"[TEST 1] Health: {d['status']} | Agents: {d['agents']}")

# Test 2: Recommend with feature scores
d = post_json(f'{API}/api/recommend', {'query': '想去东京看你的名字 夏天'})
results.append(f"\n[TEST 2] Recommend: {d['total']} results")
results.append(f"  Season: {d['parsed'].get('query_season','N/A')}")
results.append(f"  Feature weights: A={d.get('feature_weights',{}).get('accessibility',0):.2f} S={d.get('feature_weights',{}).get('season',0):.2f} P={d.get('feature_weights',{}).get('popularity',0):.2f}")

for loc in d['locations'][:3]:
    results.append(f"  #{loc['index']} {loc['name_cn']}")
    results.append(f"    final={loc.get('final_score',0):.4f} A={loc.get('accessibility_score',0):.2f} S={loc.get('season_score',0):.2f} P={loc.get('popularity_score',0):.2f}")
    results.append(f"    formula: {loc.get('formula','')[:80]}")
    results.append(f"    reasoning: {loc.get('reasoning','')[:100]}")
    # Verify formula calculation
    wa = d['feature_weights'].get('accessibility', 0.3)
    ws = d['feature_weights'].get('season', 0.2)
    wp = d['feature_weights'].get('popularity', 0.5)
    expected = wa * loc['accessibility_score'] + ws * loc['season_score'] + wp * loc['popularity_score']
    results.append(f"    verify: expected={expected:.4f} actual={loc.get('final_score',0):.4f} match={abs(expected-loc['final_score'])<0.01}")

# Test 3: Feedback and weight change
results.append(f"\n[TEST 3] Feedback & Weight Learning")
loc = d['locations'][0]
results.append(f"  Before: A={d['feature_weights'].get('accessibility',0):.2f} S={d['feature_weights'].get('season',0):.2f} P={d['feature_weights'].get('popularity',0):.2f}")
fb = post_json(f'{API}/api/feedback', {'location_id': loc['id'], 'action': 'like'})
results.append(f"  Like: {fb.get('message','')[:80]}")
w2 = post_json(f'{API}/api/recommend', {'query': '想去东京'})
results.append(f"  After: A={w2.get('feature_weights',{}).get('accessibility',0):.2f} S={w2.get('feature_weights',{}).get('season',0):.2f} P={w2.get('feature_weights',{}).get('popularity',0):.2f}")

# Test 4: Academic report
results.append(f"\n[TEST 4] Academic Report")
if d.get('academic_report'):
    results.append(f"  Report length: {len(d['academic_report'])} chars")
    results.append("  Report preview:")
    for line in d['academic_report'].split('\n')[:12]:
        results.append(f"    {line}")
else:
    results.append("  NO REPORT - MISSING!")

# Test 5: Feature engine standalone
results.append(f"\n[TEST 5] Feature Engine standalone")
import sys, os; sys.path.insert(0, os.getcwd())
from utils.feature_engine import calculate_final_score, calculate_accessibility
a = calculate_accessibility(10, 1)
s = 1.0
p = 0.95
r = calculate_final_score(a, s, p)
results.append(f"  Accessibility(10min,1transfer) = {a:.4f}")
results.append(f"  final = 0.3*{a:.4f} + 0.2*1.0 + 0.5*0.95 = {r['final_score']:.4f}")
results.append(f"  formula: {r['formula']}")

result_text = '\n'.join(results)
with open('test_v3_results.txt', 'w', encoding='utf-8') as f:
    f.write(result_text)
print("V3 tests complete! See test_v3_results.txt")
