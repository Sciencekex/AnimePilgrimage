"""批量升级种子数据 - 添加学术特征字段"""
import re

PATH = r"c:\Users\22004\Desktop\project-idea\AnimePilgrimage\database\seed_data.py"

with open(PATH, 'r', encoding='utf-8') as f:
    content = f.read()

# 每条记录的学术特征数据（基于动漫名和城市手工赋值）
# 格式: anime_name粗略匹配 -> (accessibility, season_tag, popularity, scene_tag, travel_min, transfer)
feature_map = {
    "你的名字":                        (0.85, "夏", 0.95, "都市", 10, 1),
    "孤独摇滚":                        (0.80, "秋", 0.85, "都市",  5, 1),
    "命运石之门":                      (0.75, "全年", 0.82, "都市", 5, 0),
    "秒速五厘米":                      (0.70, "春", 0.78, "都市", 8, 1),
    "言叶之庭":                        (0.78, "夏", 0.72, "都市", 5, 1),
    "吹响吧！上低音号":                (0.55, "秋", 0.80, "校园", 15, 2),
    "玉子爱情故事":                    (0.72, "春", 0.68, "都市", 3, 1),
    "轻音少女":                        (0.35, "春", 0.88, "校园", 30, 2),
    "冰菓":                            (0.40, "秋", 0.75, "校园", 20, 2),
    "灌篮高手":                        (0.65, "夏", 0.95, "海岸", 8, 1),
    "青春猪头少年不会梦到兔女郎学姐":  (0.60, "夏", 0.70, "海岸", 8, 1),
    "新世纪福音战士":                  (0.45, "全年", 0.90, "都市", 25, 2),
    "白色相簿2":                       (0.50, "冬", 0.65, "都市", 10, 1),
    "夏目友人帐":                      (0.25, "夏", 0.78, "乡村", 35, 2),
    "未闻花名":                        (0.35, "夏", 0.82, "乡村", 20, 2),
    "花开伊吕波":                      (0.30, "秋", 0.62, "温泉", 30, 2),
    "CLANNAD":                          (0.68, "春", 0.85, "校园", 8, 1),
    "我的青春恋爱物语果然有问题":      (0.62, "春", 0.72, "海岸", 8, 1),
    "比宇宙更远的地方":                (0.15, "夏", 0.55, "海岸", 45, 2),
    "LoveLive! Sunshine!!":            (0.30, "夏", 0.75, "海岸", 30, 2),
    "摇曳露营△":                      (0.20, "秋", 0.80, "乡村", 40, 2),
    "Angel Beats!":                     (0.55, "春", 0.65, "校园", 15, 2),
    "只有我不存在的城市":              (0.40, "冬", 0.58, "都市", 20, 2),
}

# 在每个 base_weight 行后插入学术特征字段
# 匹配模式: "base_weight": 1.5 后跟换行和 })
# 我们需要找出每段insert_location中的anime_name

lines = content.split('\n')
new_lines = []
i = 0
current_anime = ""
current_city = ""

while i < len(lines):
    line = lines[i]
    
    # 检测 anime_name
    m_anime = re.search(r'"anime_name"\s*:\s*"([^"]+)"', line)
    if m_anime:
        current_anime = m_anime.group(1)
    
    # 当遇到 "base_weight": 行时，在下一行插入学术特征
    if re.search(r'"base_weight"\s*:', line):
        # 找到匹配的特征值
        features = feature_map.get(current_anime, (0.5, "", 0.5, "", 60, 1))
        acc, season, pop, scene, travel, transfer = features
        
        new_lines.append(line)
        # 插入学术特征字段（保持缩进）
        indent = "        "
        new_lines.append(f'{indent}"accessibility_score": {acc},  -- 交通便利度')
        new_lines.append(f'{indent}"season_tag": "{season}",      -- 场景季节')
        new_lines.append(f'{indent}"popularity_score": {pop},      -- 跨平台人气')
        new_lines.append(f'{indent}"scene_tag": "{scene}",         -- 场景类型')
        new_lines.append(f'{indent}"travel_time_min": {travel},    -- 最近车站步行/车程分钟')
        new_lines.append(f'{indent}"transfer_count": {transfer},   -- 换乘次数')
    else:
        new_lines.append(line)
    
    i += 1

with open(PATH, 'w', encoding='utf-8') as f:
    f.write('\n'.join(new_lines))

print("Seed data upgraded with academic feature fields!")
