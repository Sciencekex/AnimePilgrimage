"""anitabi API exploration v2"""
import urllib.request, json, time

hdr = {'User-Agent': 'Mozilla/5.0'}

# Test 1: Bangumi list (huge)
t0 = time.time()
r = urllib.request.urlopen(urllib.request.Request('https://api.anitabi.cn/bangumi', headers=hdr), timeout=30)
raw = r.read()
t1 = time.time()
data = json.loads(raw)
out = []
out.append(f"=== BANGUMI LIST ===")
out.append(f"Download: {len(raw)} bytes in {t1-t0:.1f}s")
out.append(f"Type: {type(data).__name__}")
out.append(f"Items: {len(data)}")
if len(data) > 0 and isinstance(data[0], dict):
    out.append(f"First keys: {list(data[0].keys())}")
    # Show 3 sample titles
    for i in range(min(5, len(data))):
        cn = data[i].get('cn', 'N/A')
        jp = data[i].get('title', 'N/A')
        bid = data[i].get('id', 'N/A')
        city = data[i].get('city', '')
        out.append(f"  #{i}: id={bid} cn={cn} title={jp} city={city}")

# Test 2: Bangumi detail with points
try:
    r2 = urllib.request.urlopen(urllib.request.Request('https://api.anitabi.cn/bangumi/115908', headers=hdr), timeout=10)
    d2 = json.loads(r2.read())
    out.append(f"\n=== BANGUMI DETAIL (115908) ===")
    out.append(f"Keys: {list(d2.keys())}")
    out.append(f"cn: {d2.get('cn','')}")
    out.append(f"city: {d2.get('city','')}")
    out.append(f"geo: {d2.get('geo','')}")
except Exception as e:
    out.append(f"\nDetail error: {e}")

# Test 3: Try to get points list
try:
    r3 = urllib.request.urlopen(urllib.request.Request('https://api.anitabi.cn/bangumi/115908/points', headers=hdr), timeout=10)
    d3 = json.loads(r3.read())
    if isinstance(d3, list):
        out.append(f"\n=== POINTS ===")
        out.append(f"Count: {len(d3)}")
        if len(d3) > 0:
            out.append(f"First keys: {list(d3[0].keys())}")
            out.append(f"First: {json.dumps(d3[0], ensure_ascii=False)[:300]}")
except Exception as e:
    out.append(f"\nPoints error: {e}")

# Test 4: Search
try:
    body = json.dumps({"keyword": "your name"}).encode()
    req = urllib.request.Request('https://api.anitabi.cn/bangumi/search', data=body, headers={**hdr, 'Content-Type': 'application/json'})
    r4 = urllib.request.urlopen(req, timeout=10)
    d4 = json.loads(r4.read())
    out.append(f"\n=== SEARCH ===")
    out.append(f"Type: {type(d4).__name__}")
    if isinstance(d4, list):
        out.append(f"Results: {len(d4)}")
except Exception as e:
    out.append(f"\nSearch error: {e}")

result = '\n'.join(out)
with open('api_results.txt', 'w', encoding='utf-8') as f:
    f.write(result)
print(result)
