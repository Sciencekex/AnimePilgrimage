import urllib.request, json

d = json.dumps({"query": "想去东京看你的名字"}).encode()
headers = {"Content-Type": "application/json"}
req = urllib.request.Request("http://127.0.0.1:5000/api/recommend", data=d, headers=headers)
r = urllib.request.urlopen(req, timeout=30)
data = json.loads(r.read())

with open("api_test_result.txt", "w", encoding="utf-8") as f:
    f.write("Status: OK\n")
    f.write(f'Total: {data["total"]}\n')
    f.write(f'Weights: {data["feature_weights"]}\n')
    for loc in data["locations"][:3]:
        f.write(f'{loc["name_cn"]}: final={loc["final_score"]} '
                f'A={loc["accessibility_score"]} '
                f'S={loc["season_score"]} '
                f'P={loc["popularity_score"]}\n')
        f.write(f'  formula: {loc.get("formula", "")}\n')
        f.write(f'  reasoning: {loc.get("reasoning", "")}\n')

print("DONE")
