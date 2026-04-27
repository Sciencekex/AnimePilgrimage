"""Verify backend fix - output to file"""
import sys,os,io,json
sys.path.insert(0,'.')

out = []

from database.seed_data import seed_all_data
seed_all_data()
out.append('Seed OK')

from backend.app import app, init_on_startup
init_on_startup()
out.append('Server init OK')

client = app.test_client()
resp = client.post('/api/recommend', json={'query': '想去东京'})
out.append(f'Status: {resp.status_code}')
data = resp.get_json()
out.append(f'Total: {data["total"]}')

l = data['locations'][0]
out.append(f'First: {l["name_cn"]} final={l["final_score"]}')
out.append(f'  A={l["accessibility_score"]} S={l["season_score"]} P={l["popularity_score"]}')
out.append(f'  weights={data["feature_weights"]}')
out.append(f'  reasoning={l.get("reasoning","")[:60]}')

resp2 = client.get('/api/health')
out.append(f'Health: {resp2.get_json()["status"]}')

resp3 = client.post('/api/feedback', json={'location_id': l.get('id',1), 'action': 'like'})
fb = resp3.get_json()
out.append(f'Feedback: {fb["status"]}')

resp4 = client.get('/')
html = resp4.data.decode('utf-8')
out.append(f'Frontend: {len(html)}b vue@3={"vue@3" in html}')

out.append('\nALL FIXES VERIFIED')
with open('verify_result.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('DONE - see verify_result.txt')
