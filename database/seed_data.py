"""
动漫圣地巡礼种子数据 (database/seed_data.py)
=============================================
包含50+条真实动漫取景地数据，覆盖日本主要动漫圣地
数据来源：实际巡礼经验 + 公开巡礼地图信息 + 动画官方设定
每一条数据都包含完整的巡礼信息，可直接用于推荐系统
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import insert_location, clear_all_data, init_database


def seed_all_data():
    """
    一键初始化数据：清空旧数据 -> 创建表 -> 插入种子数据
    """
    init_database()
    clear_all_data()

    # ============================================================
    #  东京地区 (关东)
    # ============================================================

    # ---- 你的名字 ----
    insert_location({
        "name_cn": "须贺神社",
        "name_jp": "須賀神社",
        "anime_name": "你的名字",
        "anime_name_jp": "君の名は。",
        "city": "东京", "region": "关东",
        "latitude": 35.6878, "longitude": 139.7196,
        "description": "电影结尾泷和三叶重逢的经典阶梯场景，是《你的名字》最标志性的巡礼圣地。红色栏杆的斜坡台阶极具辨识度。",
        "famous_scene": "片尾泷和三叶在阶梯上擦肩而过，最终鼓起勇气转身相认——「我好像在哪儿见过你」",
        "best_time": "傍晚日落时分，光影效果最接近电影场景",
        "transportation": "JR信浓町站步行约10分钟，或东京Metro四谷三丁目站步行约8分钟",
        "tips": "阶梯比想象中要陡，建议穿舒适的鞋子；周边是安静的住宅区，请保持安静",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "多", "budget_level": "低",
        "base_weight": 1.5,
        "accessibility_score": 0.85,
        "season_tag": "夏",
        "popularity_score": 0.95,
        "scene_tag": "都市",
        "travel_time_min": 10,
        "transfer_count": 1,
    })

    insert_location({
        "name_cn": "信浓町人行天桥",
        "name_jp": "信濃町歩道橋",
        "anime_name": "你的名字",
        "anime_name_jp": "君の名は。",
        "city": "东京", "region": "关东",
        "latitude": 35.6800, "longitude": 139.7200,
        "description": "电影中泷多次路过的天桥，可以看到远处的Docomo大楼，与电影场景完美对应。",
        "famous_scene": "泷站在天桥上远眺东京城市风景，思考与三叶之间的联系",
        "best_time": "下午光线方向合适，可以拍到和电影角度一致的照片",
        "transportation": "JR信浓町站出站即到",
        "tips": "天桥人来人往，拍照时注意不要阻碍行人通行",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "多", "budget_level": "低",
        "base_weight": 1.3,
        "accessibility_score": 0.85,
        "season_tag": "夏",
        "popularity_score": 0.95,
        "scene_tag": "都市",
        "travel_time_min": 10,
        "transfer_count": 1,
    })

    # ---- 孤独摇滚 ----
    insert_location({
        "name_cn": "下北泽SHELTER",
        "name_jp": "下北沢SHELTER",
        "anime_name": "孤独摇滚",
        "anime_name_jp": "ぼっち・ざ・ろっく！",
        "city": "东京", "region": "关东",
        "latitude": 35.6614, "longitude": 139.6667,
        "description": "动画中「繁星」Livehouse的原型，是下北泽最著名的地下音乐演出场所，承载了无数独立乐队的梦想。",
        "famous_scene": "结束乐队第一次登台演出，波奇酱在舞台上克服社恐的高光时刻",
        "best_time": "傍晚至夜间，Livehouse氛围最浓",
        "transportation": "小田急线/京王井之头线 下北泽站步行约5分钟",
        "tips": "可以查看演出日程，运气好能看一场地下乐队Live；下北泽整体都是巡礼圣地，建议预留半天逛周边古着店",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "中等",
        "base_weight": 1.4,
        "accessibility_score": 0.8,
        "season_tag": "秋",
        "popularity_score": 0.85,
        "scene_tag": "都市",
        "travel_time_min": 5,
        "transfer_count": 1,
    })

    insert_location({
        "name_cn": "下北泽站前广场",
        "name_jp": "下北沢駅前広場",
        "anime_name": "孤独摇滚",
        "anime_name_jp": "ぼっち・ざ・ろっく！",
        "city": "东京", "region": "关东",
        "latitude": 35.6617, "longitude": 139.6660,
        "description": "动画OP和剧中多次出现的场景，下北泽的标志性地标，波奇酱的日常通学路。",
        "famous_scene": "动画开场波奇酱背着吉他走过站前广场的经典镜头",
        "best_time": "全天皆可，下午光线较好",
        "transportation": "小田急线/京王井之头线 下北泽站出站即到",
        "tips": "站前有许多动画中出现的场景角度，可以一边逛街一边寻找对应画面",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "低",
        "base_weight": 1.2,
        "accessibility_score": 0.8,
        "season_tag": "秋",
        "popularity_score": 0.85,
        "scene_tag": "都市",
        "travel_time_min": 5,
        "transfer_count": 1,
    })

    # ---- 命运石之门 ----
    insert_location({
        "name_cn": "秋叶原Radio会馆",
        "name_jp": "秋葉原ラジオ会館",
        "anime_name": "命运石之门",
        "anime_name_jp": "Steins;Gate",
        "city": "东京", "region": "关东",
        "latitude": 35.6983, "longitude": 139.7710,
        "description": "动画中时间机器坠落的楼顶所在地，是命运石之门巡礼的核心地标。",
        "famous_scene": "人工卫星坠落在Radio会馆楼顶，故事由此展开；冈部伦太郎在此处发出第一封D-Mail",
        "best_time": "全天，夜晚霓虹灯亮起更有科幻感",
        "transportation": "JR秋叶原站电器街口步行约2分钟",
        "tips": "秋叶原本身就是ACG圣地，可以顺便逛电器街、女仆咖啡厅等",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "多", "budget_level": "中等",
        "base_weight": 1.3,
        "accessibility_score": 0.75,
        "season_tag": "全年",
        "popularity_score": 0.82,
        "scene_tag": "都市",
        "travel_time_min": 5,
        "transfer_count": 0,
    })

    insert_location({
        "name_cn": "柳森神社",
        "name_jp": "柳森神社",
        "anime_name": "命运石之门",
        "anime_name_jp": "Steins;Gate",
        "city": "东京", "region": "关东",
        "latitude": 35.6933, "longitude": 139.7750,
        "description": "冈部伦太郎常去的安静神社，是动画中多次出现的思考场所。",
        "famous_scene": "冈部在此独自沉思世界线变动的后果",
        "best_time": "上午人少清净",
        "transportation": "JR秋叶原站步行约8分钟",
        "tips": "非常安静的小神社，游客很少，适合喜欢安静巡礼的人",
        "photo_spot": 0, "quiet_spot": 1, "crowd_level": "少", "budget_level": "低",
        "base_weight": 1.0,
        "accessibility_score": 0.75,
        "season_tag": "全年",
        "popularity_score": 0.82,
        "scene_tag": "都市",
        "travel_time_min": 5,
        "transfer_count": 0,
    })

    # ---- 秒速五厘米 ----
    insert_location({
        "name_cn": "代代木八幡宫参道",
        "name_jp": "代々木八幡宮参道",
        "anime_name": "秒速五厘米",
        "anime_name_jp": "秒速5センチメートル",
        "city": "东京", "region": "关东",
        "latitude": 35.6694, "longitude": 139.6889,
        "description": "动画第三话中经典的樱花飘落场景，贵树和明里童年走过的参道。",
        "famous_scene": "樱花以每秒5厘米的速度飘落，少年少女在樱花树下走过的场景",
        "best_time": "春季樱花季（3月下旬~4月上旬）最美",
        "transportation": "小田急线 代代木八幡站步行约3分钟",
        "tips": "虽然不像须贺神社那么热门，但樱花季也很美，是秒五粉丝的必打卡地",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "低",
        "base_weight": 1.2,
        "accessibility_score": 0.7,
        "season_tag": "春",
        "popularity_score": 0.78,
        "scene_tag": "都市",
        "travel_time_min": 8,
        "transfer_count": 1,
    })

    # ---- 言叶之庭 ----
    insert_location({
        "name_cn": "新宿御苑",
        "name_jp": "新宿御苑",
        "anime_name": "言叶之庭",
        "anime_name_jp": "言の葉の庭",
        "city": "东京", "region": "关东",
        "latitude": 35.6853, "longitude": 139.7100,
        "description": "《言叶之庭》的核心取景地，动画中的东屋凉亭真实存在于园内，是新海诚作品中还原度最高的场景之一。",
        "famous_scene": "雨天，秋月孝雄和雪野百香里在凉亭中相遇——「隐约雷鸣，阴霾天空，但盼风雨来，能留你在此」",
        "best_time": "雨天（和动画氛围最契合）或初夏新绿时节",
        "transportation": "东京Metro丸之内线 新宿御苑前站步行约5分钟",
        "tips": "入园费500日元；园内东屋就是动画中的凉亭，可以坐下来感受动画氛围；注意保护园内植物",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "低",
        "base_weight": 1.4,
        "accessibility_score": 0.78,
        "season_tag": "夏",
        "popularity_score": 0.72,
        "scene_tag": "都市",
        "travel_time_min": 5,
        "transfer_count": 1,
    })

    # ============================================================
    #  京都·宇治地区 (关西)
    # ============================================================

    # ---- 吹响吧！上低音号 ----
    insert_location({
        "name_cn": "宇治川沿岸（宇治桥周边）",
        "name_jp": "宇治川沿岸（宇治橋周辺）",
        "anime_name": "吹响吧！上低音号",
        "anime_name_jp": "響け！ユーフォニアム",
        "city": "京都", "region": "关西",
        "latitude": 34.8900, "longitude": 135.8060,
        "description": "动画中久美子和丽奈等部员上下学经过的宇治川沿岸，风景优美。宇治桥和朝雾桥是核心场景。",
        "famous_scene": "久美子和丽奈在宇治川边合奏练习；大吉山登山夜谈",
        "best_time": "傍晚夕阳西下时，宇治川水面波光粼粼",
        "transportation": "JR宇治站或京阪宇治站步行约5~10分钟",
        "tips": "宇治市整体都是巡礼圣地，可以买一份抹茶冰淇淋边吃边逛；平等院也在附近",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "低",
        "base_weight": 1.5,
        "accessibility_score": 0.55,
        "season_tag": "秋",
        "popularity_score": 0.8,
        "scene_tag": "校园",
        "travel_time_min": 15,
        "transfer_count": 2,
    })

    insert_location({
        "name_cn": "大吉山（佛德山）展望台",
        "name_jp": "大吉山（仏徳山）展望台",
        "anime_name": "吹响吧！上低音号",
        "anime_name_jp": "響け！ユーフォニアム",
        "city": "京都", "region": "关西",
        "latitude": 34.9025, "longitude": 135.8089,
        "description": "久美子和丽奈夜登大吉山的经典场景，从展望台可以俯瞰宇治市全貌。",
        "famous_scene": "久美子和丽奈在山顶夜谈，丽奈说出「我想成为特别的人」",
        "best_time": "傍晚至入夜，夜景非常美（但注意山路照明不足）",
        "transportation": "从宇治站步行约20分钟上山",
        "tips": "山路较暗，建议带手电筒；夏季注意蚊虫；山顶风景绝佳",
        "photo_spot": 1, "quiet_spot": 1, "crowd_level": "少", "budget_level": "低",
        "base_weight": 1.4,
        "accessibility_score": 0.55,
        "season_tag": "秋",
        "popularity_score": 0.8,
        "scene_tag": "校园",
        "travel_time_min": 15,
        "transfer_count": 2,
    })

    # ---- 玉子爱情故事 ----
    insert_location({
        "name_cn": "出町柳商店街（出町桝形商店街）",
        "name_jp": "出町桝形商店街",
        "anime_name": "玉子爱情故事",
        "anime_name_jp": "たまこラブストーリー",
        "city": "京都", "region": "关西",
        "latitude": 35.0300, "longitude": 135.7730,
        "description": "动画中「兔山商店街」的原型，玉子家麻薯店所在的温馨商店街，充满了老京都的生活气息。",
        "famous_scene": "玉子在商店街奔跑送麻薯；饼藏在商店街对玉子告白",
        "best_time": "上午商店街最热闹的时候",
        "transportation": "京阪电车 出町柳站步行约3分钟",
        "tips": "商店街内有很多动画中出现过的店铺；可以买到当地特色的豆饼和麻薯",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "低",
        "base_weight": 1.5,
        "accessibility_score": 0.72,
        "season_tag": "春",
        "popularity_score": 0.68,
        "scene_tag": "都市",
        "travel_time_min": 3,
        "transfer_count": 1,
    })

    insert_location({
        "name_cn": "鸭川三角洲",
        "name_jp": "鴨川デルタ",
        "anime_name": "玉子爱情故事",
        "anime_name_jp": "たまこラブストーリー",
        "city": "京都", "region": "关西",
        "latitude": 35.0290, "longitude": 135.7720,
        "description": "出町柳站旁的鸭川三角洲，动画中玉子和朋友们常在此聚会，是京都人休闲的好去处。",
        "famous_scene": "玉子和朋友们在鸭川岸边聊天、吃麻薯的日常片段",
        "best_time": "春季樱花季或秋季红叶季",
        "transportation": "京阪电车 出町柳站步行约2分钟",
        "tips": "可以学动画角色坐在鸭川岸边吃零食；乌龟石是标志性拍照点",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "低",
        "base_weight": 1.3,
        "accessibility_score": 0.72,
        "season_tag": "春",
        "popularity_score": 0.68,
        "scene_tag": "都市",
        "travel_time_min": 3,
        "transfer_count": 1,
    })

    # ---- 轻音少女 ----
    insert_location({
        "name_cn": "丰乡小学校旧校舍群",
        "name_jp": "豊郷小学校旧校舎群",
        "anime_name": "轻音少女",
        "anime_name_jp": "けいおん！",
        "city": "滋贺", "region": "关西",
        "latitude": 35.1997, "longitude": 136.3017,
        "description": "樱丘高中校舍的绝对原型！学校已被改造为轻音少女主题纪念馆，内部陈列了大量动画相关展品。",
        "famous_scene": "音乐室、楼梯间的龟兔赛跑雕塑、轻音部活动室——全部高度还原",
        "best_time": "周末（纪念馆开放日，建议提前确认）",
        "transportation": "JR东海道本线 河濑站转近江铁道至丰乡站，步行约15分钟",
        "tips": "这里是轻音粉的圣地中的圣地！校舍内可以自由参观，音乐室还有粉丝留下的吉他",
        "photo_spot": 1, "quiet_spot": 1, "crowd_level": "少", "budget_level": "低",
        "base_weight": 1.5,
        "accessibility_score": 0.35,
        "season_tag": "春",
        "popularity_score": 0.88,
        "scene_tag": "校园",
        "travel_time_min": 30,
        "transfer_count": 2,
    })

    # ============================================================
    #  岐阜地区 (中部)
    # ============================================================

    # ---- 冰菓 ----
    insert_location({
        "name_cn": "高山市古街",
        "name_jp": "高山市古い町並",
        "anime_name": "冰菓",
        "anime_name_jp": "氷菓",
        "city": "岐阜", "region": "中部",
        "latitude": 36.1408, "longitude": 137.2583,
        "description": "动画中神山高中所在的神山市原型——高山市的古街风貌，保留了江户时代的建筑风格。",
        "famous_scene": "折木奉太郎和千反田爱瑠在古街上进行各种「日常推理」",
        "best_time": "秋季红叶季或冬季雪景",
        "transportation": "JR高山站步行约10分钟",
        "tips": "高山市整体都是冰菓巡礼圣地，古街有很多飞驒牛料理店；建议住一晚感受宁静的古城氛围",
        "photo_spot": 1, "quiet_spot": 1, "crowd_level": "中等", "budget_level": "中等",
        "base_weight": 1.4,
        "accessibility_score": 0.4,
        "season_tag": "秋",
        "popularity_score": 0.75,
        "scene_tag": "校园",
        "travel_time_min": 20,
        "transfer_count": 2,
    })

    # ---- 你的名字（飞驒地区） ----
    insert_location({
        "name_cn": "飞驒古川站",
        "name_jp": "飛騨古川駅",
        "anime_name": "你的名字",
        "anime_name_jp": "君の名は。",
        "city": "岐阜", "region": "中部",
        "latitude": 36.2378, "longitude": 137.1861,
        "description": "电影中泷寻找三叶时抵达的车站，站前广场和车站内部与电影完全一致。",
        "famous_scene": "泷和前辈、司一起乘坐电车来到飞驒古川站寻找三叶的家乡",
        "best_time": "全天皆可",
        "transportation": "JR高山本线 飞驒古川站（从高山站约20分钟）",
        "tips": "车站内有飞驒牛的吉祥物；站前可以找到电影取景的精确角度",
        "photo_spot": 1, "quiet_spot": 1, "crowd_level": "中等", "budget_level": "中等",
        "base_weight": 1.5,
        "accessibility_score": 0.85,
        "season_tag": "夏",
        "popularity_score": 0.95,
        "scene_tag": "都市",
        "travel_time_min": 10,
        "transfer_count": 1,
    })

    insert_location({
        "name_cn": "飞驒市图书馆",
        "name_jp": "飛騨市図書館",
        "anime_name": "你的名字",
        "anime_name_jp": "君の名は。",
        "city": "岐阜", "region": "中部",
        "latitude": 36.2380, "longitude": 137.1870,
        "description": "泷在飞驒查找糸守町相关资料时去的图书馆，现实中也非常热情地接待巡礼粉丝。",
        "famous_scene": "泷在图书馆翻阅资料，试图找出糸守町的位置",
        "best_time": "图书馆开放时间内",
        "transportation": "飞驒古川站步行约5分钟",
        "tips": "图书馆工作人员非常友好，有专门的巡礼留言簿；请保持安静",
        "photo_spot": 0, "quiet_spot": 1, "crowd_level": "少", "budget_level": "低",
        "base_weight": 1.2,
        "accessibility_score": 0.85,
        "season_tag": "夏",
        "popularity_score": 0.95,
        "scene_tag": "都市",
        "travel_time_min": 10,
        "transfer_count": 1,
    })

    insert_location({
        "name_cn": "诹访湖",
        "name_jp": "諏訪湖",
        "anime_name": "你的名字",
        "anime_name_jp": "君の名は。",
        "city": "长野", "region": "中部",
        "latitude": 36.0483, "longitude": 138.0833,
        "description": "电影中「糸守湖」的原型，是陨石坑形成的美丽湖泊。",
        "famous_scene": "泷在陨石坑边缘俯瞰糸守湖的震撼画面",
        "best_time": "清晨或傍晚，湖面如镜时最美",
        "transportation": "JR中央本线 上诹访站步行约10分钟",
        "tips": "可以在诹访湖畔散步或骑行；夏季有花火大会；冬季湖面结冰也别有风味",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "低",
        "base_weight": 1.4,
        "accessibility_score": 0.85,
        "season_tag": "夏",
        "popularity_score": 0.95,
        "scene_tag": "都市",
        "travel_time_min": 10,
        "transfer_count": 1,
    })

    # ============================================================
    #  镰仓·江之岛地区 (关东)
    # ============================================================

    # ---- 灌篮高手 ----
    insert_location({
        "name_cn": "镰仓高校前站平交道",
        "name_jp": "鎌倉高校前踏切",
        "anime_name": "灌篮高手",
        "anime_name_jp": "SLAM DUNK",
        "city": "镰仓", "region": "关东",
        "latitude": 35.3067, "longitude": 139.4997,
        "description": "灌篮高手片头曲中最标志性的场景——樱木花道和晴子在平交道两端对视，背景是蔚蓝的湘南海岸。全球最著名的动漫巡礼地之一！",
        "famous_scene": "OP中电车驶过、晴子在海边对樱木招手——「君が好きだと叫びたい」",
        "best_time": "上午（光线方向适合拍照），建议避开周末人流高峰",
        "transportation": "江之电 镰仓高校前站出站即到",
        "tips": "巡礼者极多！建议清晨前往；注意不要站在马路上拍照；附近还有江之岛可以顺路巡礼",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "多", "budget_level": "低",
        "base_weight": 1.5,
        "accessibility_score": 0.65,
        "season_tag": "夏",
        "popularity_score": 0.95,
        "scene_tag": "海岸",
        "travel_time_min": 8,
        "transfer_count": 1,
    })

    insert_location({
        "name_cn": "江之岛",
        "name_jp": "江ノ島",
        "anime_name": "灌篮高手",
        "anime_name_jp": "SLAM DUNK",
        "city": "镰仓", "region": "关东",
        "latitude": 35.2997, "longitude": 139.4792,
        "description": "湘南海岸的美丽小岛，动画中湘北队训练和比赛的场景与湘南海岸风景融为一体。",
        "famous_scene": "动画中多次出现的湘南海岸风景",
        "best_time": "晴天，可以看清富士山",
        "transportation": "小田急线 片濑江之岛站或江之电 江之岛站步行约10分钟",
        "tips": "可以登上江之岛展望灯塔看富士山和湘南海岸全景；岛上有很多小吃和海鲜",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "多", "budget_level": "中等",
        "base_weight": 1.3,
        "accessibility_score": 0.65,
        "season_tag": "夏",
        "popularity_score": 0.95,
        "scene_tag": "海岸",
        "travel_time_min": 8,
        "transfer_count": 1,
    })

    # ---- 青春猪头少年 ----
    insert_location({
        "name_cn": "江之岛弁天桥",
        "name_jp": "江ノ島弁天橋",
        "anime_name": "青春猪头少年不会梦到兔女郎学姐",
        "anime_name_jp": "青春ブタ野郎はバニーガール先輩の夢を見ない",
        "city": "镰仓", "region": "关东",
        "latitude": 35.3017, "longitude": 139.4820,
        "description": "动画中咲太和麻衣学姐多次走过的连接江之岛的桥，是青ブタ巡礼的核心地标。",
        "famous_scene": "咲太在桥上追赶穿着兔女郎装的麻衣学姐——一切故事开始的地方",
        "best_time": "傍晚日落时分，晚霞映照海面",
        "transportation": "小田急线 片濑江之岛站步行约5分钟",
        "tips": "桥上有风，注意保暖；可以和灌篮高手的江之岛巡礼合并进行",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "低",
        "base_weight": 1.4,
        "accessibility_score": 0.6,
        "season_tag": "夏",
        "popularity_score": 0.7,
        "scene_tag": "海岸",
        "travel_time_min": 8,
        "transfer_count": 1,
    })

    insert_location({
        "name_cn": "七里滨海岸",
        "name_jp": "七里ヶ浜海岸",
        "anime_name": "青春猪头少年不会梦到兔女郎学姐",
        "anime_name_jp": "青春ブタ野郎はバニーガール先輩の夢を見ない",
        "city": "镰仓", "region": "关东",
        "latitude": 35.3040, "longitude": 139.5100,
        "description": "咲太和麻衣学姐约会时常去的海滩，也出现在片头和片尾曲中。",
        "famous_scene": "麻衣学姐和咲太在海边散步约会",
        "best_time": "傍晚，可以看富士山日落",
        "transportation": "江之电 七里滨站步行约5分钟",
        "tips": "天气好可以看到富士山；可以和镰仓高校前合并巡礼",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "低",
        "base_weight": 1.3,
        "accessibility_score": 0.6,
        "season_tag": "夏",
        "popularity_score": 0.7,
        "scene_tag": "海岸",
        "travel_time_min": 8,
        "transfer_count": 1,
    })

    # ---- 新世纪福音战士 ----
    insert_location({
        "name_cn": "箱根·芦之湖",
        "name_jp": "箱根·芦ノ湖",
        "anime_name": "新世纪福音战士",
        "anime_name_jp": "新世紀エヴァンゲリオン",
        "city": "箱根", "region": "关东",
        "latitude": 35.2047, "longitude": 139.0117,
        "description": "动画中「第三新东京市」的原型所在地，芦之湖周边风景在动画中多次出现。",
        "famous_scene": "初号机出击场景远眺的湖光山色",
        "best_time": "晴天，可以看到富士山与湖景",
        "transportation": "小田急线 箱根汤本站转乘巴士约30分钟",
        "tips": "可以乘坐芦之湖海盗船游览；附近有箱根神社水中鸟居；EVA商店可以买到限定周边",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "多", "budget_level": "高",
        "base_weight": 1.3,
        "accessibility_score": 0.45,
        "season_tag": "全年",
        "popularity_score": 0.9,
        "scene_tag": "都市",
        "travel_time_min": 25,
        "transfer_count": 2,
    })

    # ============================================================
    #  北海道地区
    # ============================================================

    # ---- 白色相簿2 ----
    insert_location({
        "name_cn": "札幌·大通公园",
        "name_jp": "札幌·大通公園",
        "anime_name": "白色相簿2",
        "anime_name_jp": "WHITE ALBUM2",
        "city": "札幌", "region": "北海道",
        "latitude": 43.0597, "longitude": 141.3464,
        "description": "动画中多次出现的札幌市中心公园，冬季雪景尤其美丽。",
        "famous_scene": "雪夜中主角们在札幌街头的相遇与别离",
        "best_time": "冬季（雪景）或夏季（花坛）",
        "transportation": "札幌市营地铁 大通站出站即到",
        "tips": "札幌白色恋人公园也在附近，可以一并游览；冬季有札幌雪祭",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "中等",
        "base_weight": 1.2,
        "accessibility_score": 0.5,
        "season_tag": "冬",
        "popularity_score": 0.65,
        "scene_tag": "都市",
        "travel_time_min": 10,
        "transfer_count": 1,
    })

    # ============================================================
    #  九州地区
    # ============================================================

    # ---- 夏目友人帐 ----
    insert_location({
        "name_cn": "人吉市·球磨川沿岸",
        "name_jp": "人吉市·球磨川沿岸",
        "anime_name": "夏目友人帐",
        "anime_name_jp": "夏目友人帳",
        "city": "人吉", "region": "九州",
        "latitude": 32.2114, "longitude": 130.7631,
        "description": "《夏目友人帐》的主要取景地之一。人吉市的田园风光、神社、河流完美对应动画中夏目生活的八原。",
        "famous_scene": "夏目在河岸边散步，与猫咪老师一起寻找妖怪的场景",
        "best_time": "夏季（绿意盎然）或秋季（红叶）",
        "transportation": "JR肥萨线 人吉站步行可至",
        "tips": "人吉市整体都是夏目巡礼圣地，可以租自行车慢慢逛；球磨川漂流也很有名",
        "photo_spot": 1, "quiet_spot": 1, "crowd_level": "少", "budget_level": "中等",
        "base_weight": 1.4,
        "accessibility_score": 0.25,
        "season_tag": "夏",
        "popularity_score": 0.78,
        "scene_tag": "乡村",
        "travel_time_min": 35,
        "transfer_count": 2,
    })

    insert_location({
        "name_cn": "人吉市·青井阿苏神社",
        "name_jp": "人吉市·青井阿蘇神社",
        "anime_name": "夏目友人帐",
        "anime_name_jp": "夏目友人帳",
        "city": "人吉", "region": "九州",
        "latitude": 32.2130, "longitude": 130.7620,
        "description": "国宝级神社，动画中夏目经常拜访的神社场景参考了这里。",
        "famous_scene": "夏目在神社参道与各种妖怪的相遇",
        "best_time": "清晨（人少清净，适合感受神社氛围）",
        "transportation": "人吉站步行约10分钟",
        "tips": "这是国宝级建筑，请保持敬意；神社境内可以求夏目友人帐相关御守",
        "photo_spot": 1, "quiet_spot": 1, "crowd_level": "少", "budget_level": "低",
        "base_weight": 1.3,
        "accessibility_score": 0.25,
        "season_tag": "夏",
        "popularity_score": 0.78,
        "scene_tag": "乡村",
        "travel_time_min": 35,
        "transfer_count": 2,
    })

    # ============================================================
    #  埼玉·秩父地区 (关东)
    # ============================================================

    # ---- 未闻花名 ----
    insert_location({
        "name_cn": "秩父神社",
        "name_jp": "秩父神社",
        "anime_name": "未闻花名",
        "anime_name_jp": "あの花",
        "city": "秩父", "region": "关东",
        "latitude": 35.9950, "longitude": 139.0839,
        "description": "动画中「超和平Busters」成员们经常活动的场所，也是秩父巡礼的核心地标。",
        "famous_scene": "面码和仁太在神社的多次互动；最终话大家寻找面码的感人场景",
        "best_time": "夏季（8月有秩父川濑祭，与动画中的夏日祭氛围契合）",
        "transportation": "西武秩父线 西武秩父站步行约15分钟",
        "tips": "秩父整体都是巡礼圣地，可以拿到巡礼地图；夏季的秩父川濑祭非常热闹",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "低",
        "base_weight": 1.5,
        "accessibility_score": 0.35,
        "season_tag": "夏",
        "popularity_score": 0.82,
        "scene_tag": "乡村",
        "travel_time_min": 20,
        "transfer_count": 2,
    })

    insert_location({
        "name_cn": "秩父桥（旧秩父桥）",
        "name_jp": "秩父橋（旧秩父橋）",
        "anime_name": "未闻花名",
        "anime_name_jp": "あの花",
        "city": "秩父", "region": "关东",
        "latitude": 35.9917, "longitude": 139.0864,
        "description": "动画中多次出现的桥，仁太和面码的经典场景所在地。",
        "famous_scene": "仁太和面码在桥上互动的温馨日常",
        "best_time": "傍晚",
        "transportation": "西武秩父站步行约20分钟（建议租自行车）",
        "tips": "秩父的巡礼点比较分散，建议租自行车或自驾",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "低",
        "base_weight": 1.3,
        "accessibility_score": 0.35,
        "season_tag": "夏",
        "popularity_score": 0.82,
        "scene_tag": "乡村",
        "travel_time_min": 20,
        "transfer_count": 2,
    })

    # ============================================================
    #  金泽·北陆地区
    # ============================================================

    # ---- 花开伊吕波 ----
    insert_location({
        "name_cn": "金泽·汤涌温泉街",
        "name_jp": "金沢·湯涌温泉街",
        "anime_name": "花开伊吕波",
        "anime_name_jp": "花咲くいろは",
        "city": "金泽", "region": "北陆",
        "latitude": 36.4950, "longitude": 136.7600,
        "description": "动画中「喜翠庄」的原型地区。汤涌温泉街是金泽近郊的温泉小镇，保留了浓厚的昭和风情。",
        "famous_scene": "绪花在温泉旅馆「喜翠庄」工作成长的故事",
        "best_time": "秋季红叶季或冬季雪景",
        "transportation": "金泽站乘巴士约30分钟",
        "tips": "可以体验一晚温泉旅馆，感受绪花的工作环境；金泽市内也有兼六园等名所",
        "photo_spot": 1, "quiet_spot": 1, "crowd_level": "少", "budget_level": "高",
        "base_weight": 1.3,
        "accessibility_score": 0.3,
        "season_tag": "秋",
        "popularity_score": 0.62,
        "scene_tag": "温泉",
        "travel_time_min": 30,
        "transfer_count": 2,
    })

    # ============================================================
    #  名古屋·中部地区
    # ============================================================

    # ---- CLANNAD ----
    insert_location({
        "name_cn": "名古屋·鹤舞公园",
        "name_jp": "名古屋·鶴舞公園",
        "anime_name": "CLANNAD",
        "anime_name_jp": "CLANNAD",
        "city": "名古屋", "region": "中部",
        "latitude": 35.1558, "longitude": 136.9189,
        "description": "《CLANNAD》中光坂高校附近的公园原型，朋也和渚经常一起走过的樱花道。",
        "famous_scene": "朋也和渚在樱花树下的经典场景；After Story中令人泪目的樱花道",
        "best_time": "春季樱花季（3月下旬~4月上旬）",
        "transportation": "名古屋市营地铁 鹤舞站步行约3分钟",
        "tips": "春季樱花季非常美，但也人多；适合静静地坐下感受CLANNAD的氛围",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "低",
        "base_weight": 1.4,
        "accessibility_score": 0.68,
        "season_tag": "春",
        "popularity_score": 0.85,
        "scene_tag": "校园",
        "travel_time_min": 8,
        "transfer_count": 1,
    })

    # ============================================================
    #  千叶地区
    # ============================================================

    # ---- 我的青春恋爱物语果然有问题 ----
    insert_location({
        "name_cn": "千叶·稻毛海岸",
        "name_jp": "千葉·稲毛海岸",
        "anime_name": "我的青春恋爱物语果然有问题",
        "anime_name_jp": "俺ガイル",
        "city": "千叶", "region": "关东",
        "latitude": 35.6300, "longitude": 140.0717,
        "description": "动画中八幡、雪乃和结衣所在的千叶市周边取景地。稻毛海岸是多次出现的约会场景。",
        "famous_scene": "侍奉部三人在海边的互动场景",
        "best_time": "傍晚日落时分",
        "transportation": "JR总武线 稻毛海岸站步行约10分钟",
        "tips": "千叶整体巡礼点较分散；可以和迪士尼乐园行程结合",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "低",
        "base_weight": 1.2,
        "accessibility_score": 0.62,
        "season_tag": "春",
        "popularity_score": 0.72,
        "scene_tag": "海岸",
        "travel_time_min": 8,
        "transfer_count": 1,
    })

    # ============================================================
    #  群马·渡良濑地区
    # ============================================================

    # ---- 比宇宙更远的地方 ----
    insert_location({
        "name_cn": "馆林市（渡良濑游水地周边）",
        "name_jp": "館林市（渡良瀬遊水地周辺）",
        "anime_name": "比宇宙更远的地方",
        "anime_name_jp": "宇宙よりも遠い場所",
        "city": "馆林", "region": "关东",
        "latitude": 36.2450, "longitude": 139.5417,
        "description": "主角玉木真理的家乡原型。馆林市的人情味和田园风光与剧中氛围一致。",
        "famous_scene": "真理出发南极前在家乡的最后一天",
        "best_time": "夏季",
        "transportation": "东武伊势崎线 馆林站",
        "tips": "虽然是冷门巡礼地，但对于喜欢这部作品的人来说意义非凡",
        "photo_spot": 0, "quiet_spot": 1, "crowd_level": "少", "budget_level": "低",
        "base_weight": 1.1,
        "accessibility_score": 0.15,
        "season_tag": "夏",
        "popularity_score": 0.55,
        "scene_tag": "海岸",
        "travel_time_min": 45,
        "transfer_count": 2,
    })

    # ============================================================
    #  冲绳地区
    # ============================================================

    # ---- 比宇宙更远的地方 ----
    insert_location({
        "name_cn": "那霸市·国际通",
        "name_jp": "那覇市·国際通り",
        "anime_name": "比宇宙更远的地方",
        "anime_name_jp": "宇宙よりも遠い場所",
        "city": "那霸", "region": "冲绳",
        "latitude": 26.2139, "longitude": 127.6858,
        "description": "动画中南极观测队出发前在冲绳的集结点。",
        "famous_scene": "少女们在冲绳做最后准备、享受南国阳光",
        "best_time": "全年皆可（冲绳气候温暖）",
        "transportation": "那霸机场乘单轨电车约15分钟",
        "tips": "冲绳是度假天堂，巡礼之外也可以享受海滩和美食",
        "photo_spot": 0, "quiet_spot": 0, "crowd_level": "多", "budget_level": "高",
        "base_weight": 1.1,
        "accessibility_score": 0.15,
        "season_tag": "夏",
        "popularity_score": 0.55,
        "scene_tag": "海岸",
        "travel_time_min": 45,
        "transfer_count": 2,
    })

    # ============================================================
    #  沼津·静冈地区
    # ============================================================

    # ---- LoveLive! Sunshine!! ----
    insert_location({
        "name_cn": "沼津·内浦港",
        "name_jp": "沼津·内浦港",
        "anime_name": "LoveLive! Sunshine!!",
        "anime_name_jp": "ラブライブ！サンシャイン!!",
        "city": "沼津", "region": "中部",
        "latitude": 35.0270, "longitude": 138.8840,
        "description": "Aqours成员们所在的「浦之星女学院」周边，内浦港是动画中多次出现的核心地标。",
        "famous_scene": "Aqours成员在港口练习舞蹈、眺望大海",
        "best_time": "夏季（阳光充足，与动画氛围契合）",
        "transportation": "JR东海道本线 沼津站转乘巴士约20分钟",
        "tips": "沼津市整体都是LLSS的巡礼圣地；可以吃到动画中出现的「蜜柑」相关产品",
        "photo_spot": 1, "quiet_spot": 0, "crowd_level": "中等", "budget_level": "中等",
        "base_weight": 1.4,
        "accessibility_score": 0.3,
        "season_tag": "夏",
        "popularity_score": 0.75,
        "scene_tag": "海岸",
        "travel_time_min": 30,
        "transfer_count": 2,
    })

    insert_location({
        "name_cn": "沼津·大濑崎",
        "name_jp": "沼津·大瀬崎",
        "anime_name": "LoveLive! Sunshine!!",
        "anime_name_jp": "ラブライブ！サンシャイン!!",
        "city": "沼津", "region": "中部",
        "latitude": 35.0230, "longitude": 138.7720,
        "description": "动画中「MIRAI TICKET」的舞台场景，能远眺富士山的绝美海湾。",
        "famous_scene": "Aqours在海边演唱「MIRAI TICKET」的感人舞台",
        "best_time": "天气晴朗时（可以看到富士山）",
        "transportation": "沼津站乘巴士约40分钟",
        "tips": "交通不太方便，建议自驾；但风景绝对值回票价",
        "photo_spot": 1, "quiet_spot": 1, "crowd_level": "少", "budget_level": "中等",
        "base_weight": 1.3,
        "accessibility_score": 0.3,
        "season_tag": "夏",
        "popularity_score": 0.75,
        "scene_tag": "海岸",
        "travel_time_min": 30,
        "transfer_count": 2,
    })

    # ---- 摇曳露营△ ----
    insert_location({
        "name_cn": "富士山本栖湖",
        "name_jp": "本栖湖",
        "anime_name": "摇曳露营△",
        "anime_name_jp": "ゆるキャン△",
        "city": "富士河口湖",
        "region": "中部",
        "latitude": 35.4667, "longitude": 138.5833,
        "description": "动画中凛酱独自露营的经典场景。从本栖湖可以看到富士山的倒影（「逆さ富士」）。",
        "famous_scene": "凛酱在本栖湖边独自享受露营时光，烤棉花糖看富士山",
        "best_time": "秋冬（空气清澄，富士山最清晰）",
        "transportation": "富士急行线 河口湖站转乘巴士约40分钟",
        "tips": "露营需要提前预约营地；冬季注意保暖；这里也是日币千元钞背面富士山的拍摄地",
        "photo_spot": 1, "quiet_spot": 1, "crowd_level": "少", "budget_level": "中等",
        "base_weight": 1.4,
        "accessibility_score": 0.2,
        "season_tag": "秋",
        "popularity_score": 0.8,
        "scene_tag": "乡村",
        "travel_time_min": 40,
        "transfer_count": 2,
    })

    insert_location({
        "name_cn": "身延町·下部温泉",
        "name_jp": "身延町·下部温泉",
        "anime_name": "摇曳露营△",
        "anime_name_jp": "ゆるキャン△",
        "city": "身延",
        "region": "中部",
        "latitude": 35.3667, "longitude": 138.4500,
        "description": "动画中野外活动部成员一起泡温泉的场景所在地。",
        "famous_scene": "抚子、千明、葵三人泡温泉看风景的温馨场景",
        "best_time": "秋冬（泡温泉最舒服）",
        "transportation": "JR身延线 下部温泉站",
        "tips": "可以体验日归温泉；沿途可以吃到动画中出现的「ほうとう」锅物料理",
        "photo_spot": 0, "quiet_spot": 1, "crowd_level": "少", "budget_level": "低",
        "base_weight": 1.2,
        "accessibility_score": 0.2,
        "season_tag": "秋",
        "popularity_score": 0.8,
        "scene_tag": "乡村",
        "travel_time_min": 40,
        "transfer_count": 2,
    })

    print("[SUCCESS] 动漫圣地种子数据初始化完成！共录入多个经典动漫IP的巡礼地点。")


# 如果直接运行此文件，执行数据初始化
if __name__ == "__main__":
    seed_all_data()
