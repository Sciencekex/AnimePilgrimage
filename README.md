# 🎌 动漫圣地巡礼推荐系统

**Anime Pilgrimage Recommendation System** —— 多源数据融合加权推荐算法

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Flask](https://img.shields.io/badge/Flask-3.x-lightgrey)
![Vue](https://img.shields.io/badge/Vue-3.x-green)
![SQLite](https://img.shields.io/badge/SQLite-3-orange)
![版本](https://img.shields.io/badge/version-v3.0-red)
![许可](https://img.shields.io/badge/license-MIT-yellow)

面向二次元用户的日本动漫取景地（圣地巡礼）智能推荐系统。内置50+条精选圣地数据，对接 anitabi.cn 开放API（7984部动漫），基于**多源数据融合加权推荐算法**实现智能排序，四角色协同AI Agent架构。

---

## 📸 效果展示

```
搜索："想去东京看你的名字，喜欢拍照"
         ↓
┌────────────────────────────────────────────────────┐
│  🎯 86分  须贺神社                     💾 本地     │
│  📺 你的名字  📍 东京                               │
│  交通 ████████░░ 89%  季节 ██████░░░░ 60%  人气 ██████████ 95%  │
│  💡 人气极高，巡礼必去；交通便利，适合一日游；季节适配度良好  │
│  [📋 查看详情]  [❤️ 点赞]  [👎 不喜欢]               │
└────────────────────────────────────────────────────┘
```

---

## 🏗️ 系统架构

```
┌──────────────────────────────────────────────┐
│             Vue3 SPA 前端 (樱花主题)           │
└──────────────────┬───────────────────────────┘
                   │ REST API (Flask, 14端点)
┌──────────────────┴───────────────────────────┐
│              四角色协同 AI Agent               │
│  Agent1 ──→ Agent2 ──→ Agent3 ──→ Agent4     │
│  需求解析    特征计算    融合排序    反馈学习   │
└──────────────────┬───────────────────────────┘
                   │
┌──────────────────┴───────────────────────────┐
│  SQLite 50+精选  │  anitabi.cn 7984部开放API  │
└──────────────────────────────────────────────┘
```

---

## ⚡ 核心算法

**加权融合评分公式：**

$$\text{final\_score} = w_a \times A + w_s \times S + w_p \times P$$

| 特征 | 符号 | 权重 | 含义 |
|------|------|------|------|
| 交通便利度 | A | 0.30 | 出行时间越短、换乘越少得分越高 |
| 季节适配度 | S | 0.20 | 动画场景季节与查询季节一致得分最高 |
| 跨平台人气 | P | 0.50 | 基于番组计划评分×地标数量综合计算 |

> 权重由 Agent4 根据用户反馈动态调整（±0.03/次），归一化保证 Σw = 1.0

**推荐理由示例：**
```
须贺神社: final = 0.30×0.89 + 0.20×0.60 + 0.50×0.95 = 0.8610
→ "人气极高，是巡礼必去的打卡圣地；交通非常便利，适合一日游；季节适配度良好"
```

---

## 🚀 快速开始

### 环境要求
- Python 3.8+
- 无需安装外部依赖（仅用标准库）

### 一键启动

```bash
# 1. 克隆仓库
git clone https://github.com/Sciencekex/AnimePilgrimage.git
cd AnimePilgrimage

# 2. 安装 Flask（唯一外部依赖）
pip install flask flask-cors

# 3. 启动服务器
python backend/app.py

# 4. 浏览器打开
# → http://localhost:5000
```

首次启动自动创建 SQLite 数据库并导入50+条种子数据。

---

## 📊 功能清单

| 功能 | 描述 |
|------|------|
| 🔍 自然语言搜索 | 口语化输入，无需精准关键词 |
| 🏷️ 多维度筛选 | 城市 / 动漫IP / 拍照向来 / 小众冷门 / 预算 |
| 📊 加权智能排序 | 交通×季节×人气 三项特征加权融合 |
| 💡 推荐理由 | 可解释AI——每条推荐附带推理文本 |
| 🔗 多源数据融合 | 本地精选 + anitabi.cn API 双源互补 |
| ❤️ 反馈学习 | 点赞/不喜欢 → 特征权重自适应 |
| 🧠 偏好画像 | 系统学到的用户偏好可视化 |
| 📸 实拍截图 | anitabi数据源附带实地巡礼照片 |

---

## 📁 项目结构

```
AnimePilgrimage/
├── agents/                    ← 四角色 AI Agent
│   ├── nlu_agent.py           ← Agent1: 自然语言需求解析
│   ├── matching_agent.py      ← Agent2: 多源检索 + 特征计算
│   ├── recommendation_agent.py ← Agent3: 加权融合排序 (核心)
│   └── feedback_agent.py      ← Agent4: 反馈权重学习
│
├── backend/app.py             ← Flask API 服务器 (14个REST端点)
│
├── frontend/                  ← Vue3 前端
│   ├── index.html             ← SPA 主页面
│   └── style.css              ← 二次元樱花主题
│
├── database/
│   ├── db_manager.py          ← SQLite CRUD + 特征权重管理
│   └── seed_data.py           ← 50+条种子数据 (含学术特征值)
│
├── utils/
│   ├── feature_engine.py      ← ★ 核心评分引擎
│   ├── nlp_utils.py           ← 关键词词典 (100+关键词)
│   └── anitabi_client.py      ← anitabi.cn API 客户端
│
├── docs/                      ← 文档
│   ├── 项目说明文档.md
│   ├── 架构设计说明.md
│   ├── 软件工程课程设计答辩报告.md
│   └── 答辩演讲词.md
│
├── main.py                    ← CLI 版本入口 (保留)
└── requirements.txt
```

---

## 🤖 四Agent协同

| Agent | 层级 | 职责 | 核心方法 |
|-------|------|------|---------|
| **Agent1** NLU解析 | 感知 | 自然语言 → 偏好向量 `{city, anime, season, prefs}` | `parse()` |
| **Agent2** 特征计算 | 决策 | 双源检索 + A/S/P三项特征计算 | `search()` + `calculate_location_features()` |
| **Agent3** 融合排序 | 执行 | `final = 0.3A + 0.2S + 0.5P` 降序 + 理由生成 | `calculate_final_score()` |
| **Agent4** 反馈学习 | 学习 | 点赞/不喜欢→权重±0.03→归一化 Σw=1.0 | `update_feature_weight()` |

---

## 🔌 API 接口

| 方法 | 路径 | 功能 |
|------|------|------|
| POST | `/api/recommend` | 推荐（NLU→特征→排序→理由 全流程） |
| GET | `/api/locations` | 圣地列表 |
| POST | `/api/feedback` | 点赞/不喜欢反馈 |
| GET | `/api/preferences` | 用户偏好画像 |
| GET | `/api/options` | 可用城市/动漫列表 |
| POST | `/api/anitabi/search` | anitabi动漫搜索 |
| GET | `/api/anitabi/points/:id` | 取景地点详情(含截图) |
| GET | `/api/anitabi/stats` | 数据源统计 |

---

## 📚 参考论文

- **Multi-Source Data Fusion for Anime Pilgrimage Recommendation**
- **Tourist Spot Recommendation for Anime Pilgrimage Considering Anime Features and Transportation Accessibility** (Zhou & Wang)

---

## 🧪 测试

```bash
# 本地 Agent 链路测试
python test_v3_quick.py

# API 集成测试
python test_api_quick.py

# 多源融合测试
python test_multi_source.py
```

---

## 📝 版本历史

| 版本 | Tag | 核心变化 |
|------|-----|---------|
| **v3** | `v3` | 学术加权公式 final=0.3A+0.2S+0.5P + 特征权重自适应 + 推荐理由 |
| **v2** | `v2` | Agent2双源融合 + anitabi.cn API (7984部动漫) |
| **v1** | `v1` | 四Agent协同 + Vue3前端 + SQLite 50+精选 |

```bash
git checkout v1  # 回到纯本地版
git checkout v2  # 回到双源融合版
git checkout v3  # 当前最新版
```

---

## 🛠️ 技术栈

| 层次 | 技术 | 选型理由 |
|------|------|---------|
| 前端 | Vue3 (CDN) + 原生CSS | 零构建、零npm依赖 |
| 后端 | Flask 3.x | 轻量REST API，Python标准库 |
| 数据库 | SQLite | 零配置，文件型数据库 |
| NLP | 规则关键词匹配 | 纯本地，100+关键词词典 |
| 外部API | anitabi.cn | 开源巡礼地图，7984部作品 |

---

## 📄 许可

MIT License

---

## 🙏 致谢

- [anitabi.cn](https://anitabi.cn) —— 提供开放的动漫巡礼地图 API
- [bangumi.tv](https://bangumi.tv) —— 番组计划评分数据
- 参考论文作者 —— 在动漫巡礼推荐领域的学术探索
