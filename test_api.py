"""前后端联通验证脚本"""
import urllib.request, json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print("=" * 50)
print("  前后端联通验证")
print("=" * 50)

# Test 1: Health
resp = urllib.request.urlopen('http://127.0.0.1:5000/api/health')
data = json.loads(resp.read().decode())
print(f"\n[TEST 1] Health: {data['status']} | Agents: {data['agents']}")
assert data['status'] == 'ok'

# Test 2: Recommend
req_body = json.dumps({'query': '我想去东京看你的名字，喜欢拍照'}).encode()
req = urllib.request.Request('http://127.0.0.1:5000/api/recommend', data=req_body, headers={'Content-Type': 'application/json'})
resp = urllib.request.urlopen(req)
data = json.loads(resp.read().decode())
print(f"\n[TEST 2] Recommend: {data['total']} results")
print(f"  城市={data['parsed']['city']}, 动漫={data['parsed']['anime']}")
for loc in data['locations'][:3]:
    print(f"  - {loc['name_cn']} (score={loc['match_score']})")
assert data['total'] > 0

# Test 3: Options
resp = urllib.request.urlopen('http://127.0.0.1:5000/api/options')
data = json.loads(resp.read().decode())
print(f"\n[TEST 3] Options: {len(data['cities'])} cities, {len(data['animes'])} animes")
assert len(data['cities']) > 0

# Test 4: Frontend
resp = urllib.request.urlopen('http://127.0.0.1:5000/')
html = resp.read().decode()
print(f"\n[TEST 4] Frontend: {len(html)} bytes")
print(f"  Vue3: {'vue@3' in html}, CSS: {'style.css' in html}")
assert 'vue@3' in html

# Test 5: Feedback
req_body = json.dumps({'location_id': 1, 'action': 'like'}).encode()
req = urllib.request.Request('http://127.0.0.1:5000/api/feedback', data=req_body, headers={'Content-Type': 'application/json'})
resp = urllib.request.urlopen(req)
data = json.loads(resp.read().decode())
print(f"\n[TEST 5] Feedback: {data['status']}")

# Test 6: Preferences
resp = urllib.request.urlopen('http://127.0.0.1:5000/api/preferences')
data = json.loads(resp.read().decode())
print(f"[TEST 6] Preferences: likes={data['stats']['total_likes']}, prefs={data['stats']['total_preferences']}")

print("\n" + "=" * 50)
print("  [SUCCESS] 全部6项验证通过！")
print("=" * 50)
