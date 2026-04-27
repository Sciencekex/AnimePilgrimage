"""Multi-source fusion test - file output version"""
import urllib.request, json

results = []

def post_json(url, body):
    data = json.dumps(body).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    resp = urllib.request.urlopen(req, timeout=60)
    return json.loads(resp.read())

def get_json(url):
    resp = urllib.request.urlopen(url, timeout=60)
    return json.loads(resp.read())

# Test 1
results.append("=== TEST 1: Multi-source Recommend ===")
d = post_json('http://127.0.0.1:5000/api/recommend', {'query': '想看孤独摇滚的圣地'})
results.append(f"Total: {d['total']}")
for loc in d['locations'][:5]:
    src = loc.get('_source_label', '?')
    img = 'YES' if loc.get('image') else 'no'
    results.append(f"  [{src}] {loc['name_cn']} ({loc['anime_name']}) - img:{img}")
local = sum(1 for l in d['locations'] if l.get('_source') == 'local')
remote = sum(1 for l in d['locations'] if l.get('_source') == 'anitabi')
results.append(f"Breakdown: Local={local}, Remote(anitabi)={remote}")

# Test 2
results.append("\n=== TEST 2: Search Your Name ===")
d = post_json('http://127.0.0.1:5000/api/recommend', {'query': '你的名字 东京'})
results.append(f"Total: {d['total']}")
for loc in d['locations'][:5]:
    src = loc.get('_source_label', '?')
    origin = loc.get('origin', '')
    img = 'YES' if loc.get('image') else 'no'
    results.append(f"  [{src}] {loc['name_cn']} | origin={origin} | img={img}")
local = sum(1 for l in d['locations'] if l.get('_source') == 'local')
remote = sum(1 for l in d['locations'] if l.get('_source') == 'anitabi')
results.append(f"Breakdown: Local={local}, Remote(anitabi)={remote}")

# Test 3: Anitabi search
results.append("\n=== TEST 3: Anitabi Search ===")
d = post_json('http://127.0.0.1:5000/api/anitabi/search', {'keyword': 'your name'})
results.append(f"Keyword 'your name': {d['total']} results")
for r in d['results'][:3]:
    results.append(f"  {r.get('cn','')} ({r.get('title','')}) - {r.get('city','')}")

# Test 4: Anitabi points
results.append("\n=== TEST 4: Anitabi Points ===")
if d['results']:
    bid = d['results'][0]['id']
    d2 = get_json(f'http://127.0.0.1:5000/api/anitabi/points/{bid}')
    results.append(f"Bangumi {bid} ({d['results'][0].get('cn','')}): {d2['total']} points")
    if d2['points']:
        p = d2['points'][0]
        results.append(f"  First point: {p['name_cn']}")
        results.append(f"  Geo: {p['latitude']}, {p['longitude']}")
        results.append(f"  Image: {p.get('image','')[:80]}")
        results.append(f"  Origin: {p.get('origin','')}")

# Test 5: Frontend
results.append("\n=== TEST 5: Frontend ===")
resp = urllib.request.urlopen('http://127.0.0.1:5000/', timeout=5)
html = resp.read().decode('utf-8')
for c in ['vue@3', 'anitabi', 'originURL', '_source']:
    ok = 'OK' if c in html else 'MISSING'
    results.append(f"  {c}: {ok}")

results.append("\n=== ALL TESTS COMPLETE ===")

with open('test_multi_results.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(results))
print("OK - see test_multi_results.txt")
