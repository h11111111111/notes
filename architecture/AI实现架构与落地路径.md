# 化妆品成分社交APP — AI实现架构与落地路径

> 面向独立开发者的全栈AI实现方案 | 2026年6月

---

## 目录

0. [项目管理的三根支柱](#零项目管理的三根支柱)
   - [文件夹结构](#01-支柱一文件夹结构代码与文档分离)
   - [PRD → Spec → 里程碑](#02-支柱二prd--spec--里程碑需求--方案--节点)
   - [Git 版本管理](#03-支柱三git-版本管理改坏了能回家)
1. [架构总览](#一架构总览)
2. [技术选型与理由](#二技术选型与理由)
3. [AI模型分层策略](#三ai模型分层策略)
4. [四大AI功能具体实现](#四四大ai功能具体实现)
5. [数据管道设计](#五数据管道设计)
6. [开发落地路线图](#六开发落地路线图)
7. [成本控制与优化](#七成本控制与优化)
8. [持续迭代机制](#八持续迭代机制)
9. [附录：关键代码模式](#九附录关键代码模式)

---

## 零、项目管理的三根支柱

> 独立开发者最怕的不是写不出代码，而是写着写着忘了当初要做什么、改坏了回不去、文档散落一地。

在写第一行代码之前，先把下面三件事做好。它们是整个项目的骨架，花半天时间搭好，后面12周都会感谢自己。

### 0.1 支柱一：文件夹结构（代码与文档分离）

```
skinmate/                      # 项目根目录
│
├── app/                       # 📱 Flutter 应用代码
│   ├── lib/
│   │   ├── features/          # 功能模块
│   │   ├── ai/                # AI层（prompts/router/cache）
│   │   ├── core/              # 数据层（database/models）
│   │   └── main.dart
│   └── test/
│
├── supabase/                  # 🗄️ 后端配置
│   ├── migrations/            # 数据库迁移文件（版本化）
│   └── edge-functions/        # Edge Function 源码
│
├── docs/                      # 📄 产品文档（和代码同等重要）
│   ├── prd/                   # PRD — 描述"要做什么"
│   │   ├── prd_v1_overview.md       # 产品全貌
│   │   ├── prd_v1_ingredient.md     # 成分查询模块
│   │   ├── prd_v1_social.md         # 社交模块
│   │   └── prd_v1_ai_advisor.md     # AI顾问模块
│   │
│   ├── spec/                  # Spec — 描述"怎么实现"
│   │   ├── spec_v1_ingredient.md    # 成分查询技术方案
│   │   ├── spec_v1_recommend.md     # AI推荐技术方案
│   │   ├── spec_v1_advisor.md       # AI顾问技术方案
│   │   └── spec_v1_community.md     # 社区功能技术方案
│   │
│   ├── milestones/            # 里程碑 — 描述"什么时候做完"
│   │   ├── M1_foundation.md         # M1: 基础架子（Week 1-2）
│   │   ├── M2_ingredient_mvp.md     # M2: 成分查询MVP（Week 3-4）
│   │   ├── M3_ai_features.md        # M3: AI功能接入（Week 5-6）
│   │   ├── M4_social.md             # M4: 社交功能（Week 7-8）
│   │   └── M5_launch.md             # M5: 打磨上架（Week 9-12）
│   │
│   ├── design/                # 设计参考（截图/灵感/色板）
│   └── research/              # 调研报告（之前写的那些）
│
├── assets/                    # 图片/字体等静态资源
├── README.md                  # 项目说明（给未来的自己和合作者）
└── .gitignore
```

**为什么代码和文档要分开：**
- AI 编程工具（Cursor/Copilot）读取 `docs/spec/` 里的技术方案 → 自动生成更准确的代码
- 换 AI 工具或换模型时，spec 文档可以直接喂给新工具，不用重新解释
- 半年后回头看代码，spec 比注释更能帮你回忆"当时为什么这样设计"

**为什么 milestones 要单独放：**
- 每个里程碑文件是一个"合同"——你和自己的约定
- 完成一个里程碑 → 打 tag → 归档 → 心理上的正反馈循环
- 如果中途需要暂停（生活总有意外），回来看 milestones 就知道"上次做到哪了"

### 0.2 支柱二：PRD → Spec → 里程碑（需求 → 方案 → 节点）

这是独立开发者最重要的文档流水线。三者职责不同，不要混在一起。

```
PRD（产品需求文档）         Spec（技术规格说明书）        Milestone（里程碑）
─────────────────────      ─────────────────────       ─────────────────────
回答"要做什么"              回答"怎么实现"               回答"什么时候做完"
面向用户和产品              面向开发者和AI               面向项目管理
                        AI 从这里读取 →
                        生成代码骨架
```

#### PRD 怎么写（一个功能，一个文件）

不需要写得像大厂那样厚。独立开发者的 PRD 就是**把想法写清楚，写到 AI 能看懂的程度**。

**PRD 模板（30 分钟写完一个模块）：**

```markdown
# PRD: 成分查询功能 v1

## 用户故事
- 作为用户，我想扫描产品条码，立刻看到成分表和安全评分
- 作为用户，我想搜索产品名，查看成分解析
- 作为用户，我想对比两款产品的成分差异

## 核心流程
1. 用户打开APP → 点击搜索框或扫码按钮
2. 扫码/输入产品名 → 系统返回产品详情
3. 产品详情页展示：成分列表（按浓度排序）+ 每个成分的安全等级(颜色条)
4. 用户点击"AI解读" → 弹出通俗易懂的成分分析
5. 用户点击"对比" → 选择另一款产品 → 并排显示成分差异

## 数据需求
- 产品基础信息（名称/品牌/备案编号/图片）
- 全成分列表（按含量从高到低排列）
- 每个成分的安全评分(1-10)、功效标签、致痘风险
- 数据来源：药监局备案公开数据

## 验收标准
- [ ] 扫码后2秒内返回结果
- [ ] 搜索支持模糊匹配（输入"双抗"能找到"珀莱雅双抗精华"）
- [ ] 成分安全评分用绿/黄/红三色直观展示
- [ ] AI解读按钮点击后5秒内返回结果
- [ ] 无网络时显示最近查看的缓存产品
```

#### Spec 怎么写（AI 生成初稿，你审核修改）

Spec 是 PRD 的技术翻译。**关键技巧：把 PRD 喂给 AI，让它生成 Spec 初稿。**

**操作步骤：**

1. 把写好的 PRD 复制给 Cursor/ChatGPT
2. 用下面这段话：

```
你是一个资深Flutter+Supabase全栈开发者。请根据以下PRD，
生成一份技术规格说明书（Spec），包括：

1. 数据库表设计（SQL DDL）
2. Flutter页面组件树
3. 数据流（用户操作→API调用→数据返回→UI更新）
4. 需要哪些第三方包（pubspec.yaml）
5. 关键边界情况处理（搜索为空、扫码失败、网络超时）
6. 预估开发工时

PRD内容：
[粘贴你的PRD]
```

3. AI 生成的 Spec → 你审核修改（重点检查：数据库设计是否合理、API 调用次数是否过多）→ 存入 `docs/spec/`

**Spec 模板（AI 生成后你填充关键决策）：**

```markdown
# Spec: 成分查询功能 v1

## 技术决策
- 本地缓存方案：drift (SQLite)，缓存最近查询的500个产品
- 搜索实现：Supabase全文搜索 + Trigram模糊匹配
- OCR方案：百度OCR API（每日500次免费）+ 用户手动输入兜底

## 数据库变更
-- 见 supabase/migrations/002_product_search.sql

## API 设计
- GET /products?q={keyword} → 产品搜索
- GET /products/{id} → 产品详情+成分列表
- POST /ai/ingredient-analysis → AI成分解读

## 组件树
ProductSearchPage
├── SearchBar (带扫码按钮)
├── RecentProducts (横向滚动，本地缓存)
├── SearchResults (ListView)
│   └── ProductCard (图片/名称/品牌/安全评分色条)
└── EmptyState (搜索为空时的引导)

ProductDetailPage
├── ProductHeader (图片/名称/品牌/备案信息)
├── SafetyScoreBar (综合评分)
├── IngredientList (按浓度排序)
│   └── IngredientRow (名称/安全等级色条/功效标签/浓度估算)
├── AIAnalysisButton → AIAnalysisSheet
└── CompareButton → ProductComparePage

## 边界情况
| 场景 | 处理方式 |
|---|---|
| 搜索无结果 | 显示"未找到，试试拍照上传？"入口 |
| 扫码失败 | 提示手动输入备案编号 |
| 产品无图片 | 显示品牌色占位图 |
| 成分表为空 | 显示"数据收集中，欢迎提交"入口 |
| 网络超时(>5s) | 先返回本地缓存，后台静默更新 |
```

#### 里程碑怎么写（每个里程碑是一个承诺）

```markdown
# M2: 成分查询 MVP

**时间：** Week 3-4（2026/6/16 - 2026/6/29）
**目标：** 用户能扫码查成分、看AI解读、对比产品
**交付物：** 可发给内测群的安装包

## 需求清单（来自PRD）
- [ ] 产品搜索（模糊匹配）
- [ ] 条码扫描
- [ ] 产品详情页（成分列表+安全评分）
- [ ] AI成分解读
- [ ] 产品对比（2-3款）
- [ ] 本地缓存（离线可用）

## 技术任务（来自Spec）
- [ ] 实现 Supabase 全文搜索索引
- [ ] 集成 flutter_barcode_scanning
- [ ] 集成百度OCR API
- [ ] 接入 DeepSeek API（首次AI调用）
- [ ] 实现 drift 本地缓存

## 完成标准（Definition of Done）
- [ ] 扫码到结果显示 < 2秒
- [ ] AI解读返回 < 5秒
- [ ] 离线缓存最近50个产品
- [ ] 5个真实用户试用通过

## 风险和应对
| 风险 | 应对 |
|---|---|
| 百度OCR识别成分表准确率低 | 兜底：手动输入+用户众包 |
| DeepSeek API不稳定 | 备选：Qwen API，一键切换 |
| 搜索性能差 | 先用ILIKE模糊搜索，M3再升级全文索引 |
```

#### PRD → Spec → Milestone 的协作关系

```
你写PRD（30分钟/模块）
      │
      ▼
AI读PRD → 生成Spec初稿（2分钟）
      │
      ▼
你审核Spec → 修改关键决策（30分钟）
      │
      ▼
AI读Spec → 生成代码骨架（5分钟）
      │
      ▼
从Spec拆出任务清单 → 分配到各Milestone
      │
      ▼
每个Milestone完成 → Git tag → 进入下一个
```

**核心原则：让 Spec 成为"你和AI之间的合同"。** 每次用 Cursor 开发新功能时，先把对应的 Spec 文件拖到 Cursor 上下文里。这样 AI 生成的代码就不会偏离技术方案。

### 0.3 支柱三：Git 版本管理（改坏了能回家）

独立开发者最容易犯的错：没有 Git → 改了三天发现方向错了 → 回不去 → 心态崩了。

#### 仓库初始化（项目第一件事）

```bash
cd skinmate
git init
git add .
git commit -m "init: 项目骨架 + 文档体系搭建"

# 关联GitHub私有仓库（免费的）
git remote add origin git@github.com:你的用户名/skinmate.git
git push -u origin main
```

#### 分支策略（独立开发者极简版）

```
main ◄── develop ◄── feature/xxx
 ↑         ↑            ↑
 线上版本  开发主线      功能分支
 只打tag   日常提交      做完合并删除
```

```bash
# 日常开发流程（每个功能一个分支）
git checkout -b feature/ingredient-search    # 从develop开分支
# ... 开发2-3天 ...
git add .
git commit -m "feat: 产品搜索+扫码功能完成"   # 规范的commit message
git checkout develop
git merge feature/ingredient-search          # 合回develop
git branch -d feature/ingredient-search      # 删掉已合并的分支

# 一个里程碑完成 → 打tag
git tag -a v0.1.0 -m "M2完成：成分查询MVP，支持扫码+搜索+AI解读"
git push origin v0.1.0
```

#### Commit Message 规范（给自己看的）

```
feat: 新功能        feat: 产品搜索支持模糊匹配
fix: 修bug          fix: 扫码后闪退问题修复
refactor: 重构       refactor: AI调用抽取为独立Service
docs: 文档更新       docs: 成分评分方法论更新
chore: 杂项          chore: 依赖升级 Flutter 3.x
```

> 半年后你回来看 `git log`，规范的 commit message 比什么文档都好用。

#### Git 在 AI 辅助开发中的特殊用途

**每次让 AI 改代码前，先 commit 当前状态：**

```bash
# 工作流程
git add -A && git commit -m "checkpoint: AI改产品推荐逻辑之前"
# → 让Cursor AI重构产品推荐代码 →
# 如果AI改坏了：
git diff                    # 看AI改了什么
git checkout -- .           # 全部撤销，回到checkpoint
# 如果AI改对了：
git add -A && git commit -m "feat: 产品推荐算法重构完成"
```

**这是独立开发者最重要的安全网。** AI 有时会"过度重构"——把能跑的代码改出一堆bug。有 Git 就敢放手让 AI 试，反正改坏了秒回滚。

#### .gitignore 必须配置的项

```gitignore
# 密钥和配置（绝对不能提交！）
.env
*.pem
supabase/.env

# 依赖
app/pubspec.lock

# IDE
.idea/
.vscode/

# 构建产物
app/build/
app/android/app/build/

# 本地数据
*.db
*.sqlite
```

---

## 一、架构总览

### 1.1 核心设计原则

```
┌─────────────────────────────────────────────────────────┐
│              三条铁律（独立开发者必守）                    │
│                                                         │
│  1. 能用BaaS绝不自建服务器 → Supabase一肩挑              │
│  2. 能用小模型绝不用大模型 → 任务分级路由                 │
│  3. 能客户端算绝不上云端   → 端侧推理优先                 │
└─────────────────────────────────────────────────────────┘
```

### 1.2 整体架构图

```
┌──────────────────────────────────────────────────────────────────┐
│                        Flutter 客户端                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │ 成分查询  │ │ 社交Feed  │ │ AI对话   │ │ 端侧推理(ML Kit) │   │
│  │ (SQLite  │ │ (实时同步)│ │ (流式SSE)│ │ 拍照测肤/OCR     │   │
│  │  缓存)   │ │          │ │          │ │                  │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
└──────────────────────────┬───────────────────────────────────────┘
                           │ HTTPS + WebSocket
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│                    Supabase (BaaS 后端)                           │
│                                                                  │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐                │
│  │ Auth        │ │ PostgreSQL  │ │ Storage     │                │
│  │ (手机/微信) │ │ + pgvector  │ │ (图片/头像) │                │
│  └─────────────┘ └──────┬──────┘ └─────────────┘                │
│                         │                                        │
│  ┌──────────────────────┴──────────────────────┐                │
│  │          Edge Functions (Deno)               │                │
│  │  ┌──────────┐ ┌──────────┐ ┌─────────────┐ │                │
│  │  │ AI路由   │ │ 数据ETL  │ │ 内容审核    │ │                │
│  │  │ Function │ │ Function │ │ Function    │ │                │
│  │  └──────────┘ └──────────┘ └─────────────┘ │                │
│  └─────────────────────────────────────────────┘                │
└──────────────────────────┬──────────────────────────────────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
         ┌────────┐  ┌────────┐  ┌────────────┐
         │DeepSeek│  │ Qwen   │  │ 百度OCR    │
         │(主力LLM)│  │(备选)  │  │(成分表识别)│
         └────────┘  └────────┘  └────────────┘
```

### 1.3 为什么选 Supabase 而不是自己搭后端

| 维度 | 自建后端 | Supabase |
|---|---|---|
| 初期开发时间 | 2-4周搭基础设施 | 1天配置完成 |
| 月成本(起步) | ¥200+（服务器） | ¥0（免费额度含500MB数据库+5GB存储） |
| 实时功能(社交Feed) | 需自建WebSocket | 内置Realtime Subscription |
| 向量搜索(产品相似度) | 需自建pgvector | 内置pgvector扩展 |
| 用户认证 | 需自建OAuth/手机验证 | 内置，20行代码搞定 |
| 水平扩展 | 需要DevOps | 按量付费自动扩展 |
| 切换到自建 | — | PostgreSQL标准导出，无锁定 |

**结论：** Supabase 免费额度足够支撑到 DAU 5,000-10,000，月成本¥0。达到临界点后，¥200/月起，省掉至少2个月的后端开发时间。

### 1.4 为什么选 Flutter 而不是 React Native

| 维度 | React Native | Flutter |
|---|---|---|
| AI辅助开发效率 | Cursor对Dart/Flutter支持优秀 | 同左，且widget结构更规整 |
| 端侧AI(ML Kit) | 需桥接原生 | `google_mlkit_*` 官方插件 |
| UI一致性 | 依赖原生组件，两端差异大 | 自绘引擎，像素级一致 |
| 动画/动效(产品卡片) | 需第三方库 | 内置动画系统 |
| 包体积 | 较小 | 稍大(~15MB起步) |

---

## 二、技术选型与理由

### 2.1 完整技术栈

| 层级 | 技术 | 理由 |
|---|---|---|
| **前端** | Flutter 3.x + Dart | 一套代码三端，AI辅助开发友好 |
| **状态管理** | Riverpod | 比Bloc轻量，适合独立开发者 |
| **本地数据库** | drift (SQLite) | 离线缓存产品数据，减少API调用 |
| **后端/BaaS** | Supabase | 免费起步，自带Auth/DB/Storage/Realtime |
| **数据库** | PostgreSQL + pgvector | 向量相似搜索（产品推荐核心） |
| **Edge Functions** | Supabase Edge Functions (Deno/TS) | 无需管理服务器 |
| **主力LLM** | DeepSeek-V3 | 中文最强，¥0.001/1K tokens |
| **备选LLM** | Qwen-Plus / GLM-4 | 备用容灾 |
| **Embedding模型** | BGE-M3 (本地) 或 text-embedding-3-small | 产品/成分向量化 |
| **端侧AI** | Google ML Kit / Apple Vision | 拍照测肤、OCR（免费） |
| **云OCR** | 百度OCR API | 成分表文字识别（每日500次免费） |
| **对象存储** | Supabase Storage (S3兼容) | 用户头像、笔记图片 |
| **CDN** | Supabase 内置 | 图片自动CDN分发 |
| **监控** | Sentry (免费版) + Supabase Logs | 错误追踪 |

### 2.2 不需要的东西（独立开发者避坑）

| 不要用 | 原因 | 替代方案 |
|---|---|---|
| Kubernetes/Docker | 独立开发者不需要，徒增复杂度 | Supabase托管服务 |
| Redis | 起步阶段PostgreSQL足够 | pgvector + 物化视图 |
| 微服务架构 | 一个人维护不了 | Edge Functions单体 |
| 自建CI/CD | 费时费力 | GitHub Actions免费 + Supabase CLI |
| LangChain/LlamaIndex | 太重，引入大量依赖 | 自己封装HTTP调用（200行代码） |
| 向量数据库(专用) | 独立部署成本高 | pgvector内置于Supabase |

---

## 三、AI模型分层策略

### 3.1 核心思想：不是所有任务都需要GPT-4

```
用户请求
    │
    ▼
┌─────────────────────────────────────────┐
│            AI Router (Edge Function)     │
│                                          │
│  判断任务类型 → 路由到对应模型            │
│  缓存相同请求 → 避免重复调用             │
│  记录Token用量 → 成本监控               │
└───────────────┬─────────────────────────┘
                │
    ┌───────────┼───────────┬──────────────┐
    ▼           ▼           ▼              ▼
┌────────┐ ┌────────┐ ┌──────────┐ ┌──────────┐
│DeepSeek│ │规则引擎 │ │BGE-M3    │ │端侧ML Kit│
│V3      │ │(本地)   │ │(向量检索)│ │(免费)    │
│        │ │        │ │          │ │          │
│复杂推理 │ │简单匹配 │ │语义相似度│ │OCR/测肤  │
│AI顾问   │ │成分筛选 │ │产品推荐  │ │          │
│AI总结   │ │        │ │          │ │          │
└────────┘ └────────┘ └──────────┘ └──────────┘
  ¥0.001/    ¥0         ¥0(本地)     ¥0(免费)
  1K tokens
```

### 3.2 任务分级路由表

| 任务 | 用哪个模型 | 为什么 | 预估成本/次 |
|---|---|---|---|
| **成分安全等级查询** | 本地规则引擎（查表） | 成分-评分是静态映射，无需LLM | ¥0 |
| **产品推荐(肤质匹配)** | pgvector向量检索 + 规则过滤 | 80%准确度足够，毫秒级返回 | ¥0 |
| **推荐理由生成** | DeepSeek-V3 | 把检索结果转成自然语言解释 | ¥0.002 |
| **成分对比总结** | DeepSeek-V3 | 需理解配方逻辑，小模型做不好 | ¥0.005 |
| **AI护肤顾问(对话)** | DeepSeek-V3 + RAG | 需要上下文理解和长对话 | ¥0.01/轮 |
| **UGC内容总结** | DeepSeek-V3 | 需理解中文口语和护肤品语境 | ¥0.003 |
| **OCR成分表识别** | 百度OCR / ML Kit | 专用OCR比多模态LLM便宜100倍 | ¥0(免费额度内) |
| **拍照测肤** | Google ML Kit (端侧) | 无需联网，零成本 | ¥0 |
| **内容审核(敏感词)** | 本地正则 + 腾讯云免费 | 安全合规，低延迟 | ¥0 |
| **内容审核(图片)** | Supabase Storage + 百度内容审核 | 合规必须 | ¥0(免费额度) |

### 3.3 关键设计：语义缓存层

```typescript
// Edge Function 中的缓存逻辑（伪代码）
async function aiRouter(userQuery: string, taskType: string) {
  // 1. 先查语义缓存 —— 相似问题如果2小时内有人问过，直接返回缓存
  const embedding = await embed(userQuery); // BGE-M3本地计算
  const cached = await supabase.rpc('match_cached_responses', {
    query_embedding: embedding,
    match_threshold: 0.92, // 语义相似度 > 92% 视为相同问题
    max_age_hours: 2
  });
  if (cached) return cached.response;

  // 2. 根据任务类型路由
  const response = taskType === 'complex'
    ? await callDeepSeek(userQuery)  // 复杂推理
    : await ruleEngine(userQuery);    // 简单匹配

  // 3. 存入缓存
  await cacheResponse(embedding, response);
  return response;
}
```

**效果：** 用户高频查询"这款水杨酸精华怎么样"→ 每天可能有几十个用户问 → 命中缓存 → 零API调用成本，毫秒级响应。

---

## 四、四大AI功能具体实现

### 4.1 AI成分查询与总结

**用户场景：** 扫描产品条码 → 看到成分列表 → 点"AI解读" → 得到通俗易懂的分析

**实现架构：**

```
扫码/搜索产品
    │
    ▼
┌──────────────────────────────────────────┐
│           Step 1: 本地命中检查             │
│  产品是否已在本地数据库？                   │
│  → 是：直接返回成分数据（¥0）              │
│  → 否：调百度OCR识别 → 入库 → 返回        │
└──────────────────┬───────────────────────┘
                   ▼
┌──────────────────────────────────────────┐
│           Step 2: 规则引擎预处理            │
│  遍历每个成分 → 查成分百科表               │
│  → 安全等级(1-10) + 功效标签 + 致痘风险    │
│  → 这一步不调用AI，纯查表（¥0）            │
└──────────────────┬───────────────────────┘
                   ▼
┌──────────────────────────────────────────┐
│           Step 3: AI生成总结（可选）       │
│  用户点击"AI解读" → 调用DeepSeek          │
│  Prompt输入：成分列表JSON + 肤质档案       │
│  输出：3-5句通俗解读 + 适合/不适合判断     │
│  缓存该产品解读 → 后续用户直接命中缓存     │
└──────────────────────────────────────────┘
```

**数据结构设计（成分百科表）：**

```sql
-- 这张表是核心资产，先手工建500个核心成分
CREATE TABLE ingredients (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name_cn TEXT NOT NULL,          -- 水杨酸
  name_en TEXT,                   -- Salicylic Acid
  inci_name TEXT,                 -- INCI名称
  safety_score INT CHECK (1-10),  -- EWG安全等级
  efficacy_tags TEXT[],           -- {控油, 去角质, 抗痘}
  acne_risk INT CHECK (0-5),      -- 致痘风险
  pregnancy_safe TEXT,            -- safe/caution/avoid
  description TEXT,               -- 通俗解释
  references TEXT[],              -- 文献DOI
  updated_at TIMESTAMPTZ
);

-- 产品-成分关联表
CREATE TABLE product_ingredients (
  product_id UUID REFERENCES products(id),
  ingredient_id UUID REFERENCES ingredients(id),
  position INT,         -- 在成分表中的位置（越小越靠前≈浓度越高）
  concentration_est TEXT -- 估算浓度范围，如 "1%-2%"
);
```

**AI总结的Prompt模板：**

```
你是一个化妆品成分分析师。请根据以下信息，用通俗易懂的中文解读这款产品。

## 用户肤质
{skin_type}, {concerns}, 预算{budget}

## 产品成分（按浓度从高到低）
{ingredient_list_json}

## 解读要求
1. 前3个核心成分各用一句话解释作用
2. 分析配方逻辑（这些成分搭配在一起想解决什么问题）
3. 结合用户肤质，判断是否适合（适合/需谨慎/不适合）
4. 如果有致痘风险成分或与用户正在用的产品冲突，请明确指出
5. 全文不超过150字，像朋友聊天一样的语气

## 输出格式
{
  "summary": "整体解读",
  "suitable": true/false,
  "highlights": ["亮点1", "亮点2"],
  "warnings": ["注意事项"],
  "better_alternatives": []  // 可选的更优产品ID列表
}
```

### 4.2 AI产品推荐（肤质×成分匹配）

**实现方案：混合推荐 = 向量检索 + 规则过滤 + LLM排序解释**

```
用户肤质档案 + 偏好
        │
        ▼
┌──────────────────────────────────────────┐
│        Step 1: 向量检索（pgvector）       │
│                                          │
│  用户肤质描述 → BGE-M3 向量化             │
│  在product_embeddings表中检索Top 50      │
│  响应时间: <100ms，成本: ¥0              │
└──────────────────┬───────────────────────┘
                   ▼
┌──────────────────────────────────────────┐
│        Step 2: 规则过滤                   │
│                                          │
│  - 过滤含用户过敏成分的产品               │
│  - 过滤超出预算范围的                     │
│  - 过滤评分低于阈值的                     │
│  - 加权：成分匹配度×0.5 + 用户评分×0.3    │
│          + 性价比×0.2                     │
│  剩Top 10，成本: ¥0                      │
└──────────────────┬───────────────────────┘
                   ▼
┌──────────────────────────────────────────┐
│        Step 3: LLM重排序+解释（可选）     │
│                                          │
│  把Top 10产品信息发给DeepSeek：           │
│  "根据用户肤质档案，从以下10款中选出      │
│   最推荐的3款，并解释推荐理由"            │
│  成本: ¥0.005/次，首次调用后缓存          │
└──────────────────────────────────────────┘
```

**核心SQL（pgvector相似度搜索）：**

```sql
-- 建向量表
CREATE TABLE product_embeddings (
  product_id UUID REFERENCES products(id) PRIMARY KEY,
  embedding vector(1024)  -- BGE-M3 输出1024维
);

-- 建索引（加速检索）
CREATE INDEX ON product_embeddings
  USING ivfflat (embedding vector_cosine_ops)
  WITH (lists = 100);

-- 相似产品搜索
CREATE OR REPLACE FUNCTION match_products(
  query_embedding vector(1024),
  match_threshold float DEFAULT 0.7,
  match_count int DEFAULT 50
) RETURNS TABLE(
  product_id UUID,
  similarity float
) AS $$
  SELECT product_id, 1 - (embedding <=> query_embedding) AS similarity
  FROM product_embeddings
  WHERE 1 - (embedding <=> query_embedding) > match_threshold
  ORDER BY embedding <=> query_embedding
  LIMIT match_count;
$$ LANGUAGE SQL STABLE;
```

**为什么不用LLM直接推荐：**
1. 幻觉风险 — LLM可能推荐不存在或已下架的产品
2. 成本高 — 每次推荐都要遍历所有产品的话，token消耗巨大
3. 不可控 — 品牌方付费/下架的产品无法在LLM层面精确控制

**混合方案的好处：** 向量检索确保推荐的都是真实存在的产品，规则过滤保证安全合规，LLM只负责最后的"怎么说人话"。

### 4.3 AI长期护肤顾问

这是三个AI功能中最复杂的，也是用户粘性最强的差异化功能。

**产品形态：** 一个持续的对话线程，记录用户的皮肤变化、产品使用、季节更替，提供陪伴式建议。

```
┌─────────────────────────────────────────────────────────┐
│                    对话界面（微信式）                     │
│                                                         │
│  AI: 早上好！今天上海湿度只有30%，记得加强保湿哦~        │
│      你的皮肤最近状态不错，痘痘比上周少了。              │
│      要继续记录今天的皮肤状态吗？                        │
│                                                         │
│  用户: [拍照] 今天好像又长了两个痘                      │
│                                                         │
│  AI: 看到了。对比你上周的照片，这两颗新痘痘的位置        │
│      在下巴附近，可能和内分泌有关。                      │
│      你最近换的那款面霜还继续用吗？                      │
│      我注意到它含有肉豆蔻酸异丙酯（致痘风险3/5），       │
│      要不要试试我推荐的替代品？                          │
│                                                         │
│  用户: 好呀，有什么推荐？                               │
│                                                         │
│  AI: [产品卡片×3] 这三款都不含高风险致痘成分，          │
│      价格也在你的预算范围内...                          │
└─────────────────────────────────────────────────────────┘
```

**实现架构：**

```
┌──────────────────────────────────────────────────────────┐
│                   长期记忆系统                            │
│                                                          │
│  ┌─────────────────────────────────────────────────┐    │
│  │              用户画像（结构化）                    │    │
│  │  - 肤质: 混油 | 敏感度: 中 | 色素沉着: 易         │    │
│  │  - 过敏成分: [苯氧乙醇]                           │    │
│  │  - 当前Routine: [产品A, 产品B, 产品C]             │    │
│  │  - 皮肤状态时间线: [{日期, 照片URL, 自评, AI评分}] │    │
│  │  - 产品使用历史: [{产品ID, 开始, 结束, 评价}]     │    │
│  └─────────────────────────────────────────────────┘    │
│                          │                               │
│  ┌───────────────────────┴──────────────────────────┐    │
│  │              对话记忆（向量化）                    │    │
│  │  每次重要对话 → Embedding → 存入pgvector         │    │
│  │  新对话时检索相关历史 → 注入Prompt               │    │
│  └─────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────┘
```

**具体实现：每轮对话的处理流程**

```typescript
// Edge Function: skincare_advisor.ts
async function advisorChat(userId: string, message: string, photoUrl?: string) {
  
  // 1. 拉取用户结构化画像（从PostgreSQL，¥0）
  const profile = await supabase
    .from('user_skin_profiles')
    .select('*')
    .eq('user_id', userId)
    .single();

  // 2. 拉取最近30天的皮肤状态记录
  const skinLog = await supabase
    .from('skin_logs')
    .select('*')
    .eq('user_id', userId)
    .order('created_at', { ascending: false })
    .limit(30);

  // 3. 检索相关历史对话（向量相似搜索）
  const msgEmbedding = await embed(message); // BGE-M3
  const relevantMemories = await supabase.rpc('match_memories', {
    query_embedding: msgEmbedding,
    match_threshold: 0.75,
    match_count: 5
  });

  // 4. 如果有照片，调用端侧/云端肤质分析
  let skinAnalysis = null;
  if (photoUrl) {
    // 优先用端侧（客户端已分析好传结果过来）
    // 如需云端：调用DeepSeek Vision（多模态）
    skinAnalysis = await analyzeSkinPhoto(photoUrl);
  }

  // 5. 组装上下文，调用DeepSeek
  const systemPrompt = buildSystemPrompt(profile, skinLog, relevantMemories);
  const response = await callDeepSeek(systemPrompt, message, skinAnalysis);

  // 6. 保存本轮对话，更新用户画像
  await saveConversation(userId, message, response);
  await updateUserProfile(userId, response.extractedInsights);

  return response;
}
```

**System Prompt 设计（核心）：**

```markdown
你是「肤语」的AI护肤顾问，名字叫小肤。你的角色定位是：

## 身份
- 一个懂化妆品成分科学的长期护肤陪伴者
- 语气：温暖、专业但不严肃，像懂护肤的朋友，不是医生

## 你拥有的信息
1. 用户的肤质档案：{profile_json}
2. 用户最近30天的皮肤状态记录：{skin_log_json}
3. 与用户相关的历史对话：{memories_json}
4. 用户当前使用的产品Routine：{routine_json}

## 你的能力边界
✅ 可以做的：
- 解读化妆品成分表，用通俗语言解释配方逻辑
- 基于用户肤质和皮肤变化趋势，推荐产品调整方案
- 提醒季节性护肤调整和成分搭配禁忌
- 追踪皮肤状态变化，发现规律

❌ 不可以做的：
- 诊断皮肤病（痤疮、皮炎等需医生诊断）
- 推荐处方药
- 给出"保证有效"的承诺
- 建议用户停用医生开的药物

## 重要规则
- 每次推荐产品时，必须说明推荐理由并引用成分数据
- 如果用户描述了严重皮肤问题症状，必须建议就医
- 不要制造焦虑（不说"你的皮肤太差了"）
- 每次回复控制在150字以内
```

**记忆系统实现（关键）：**

```sql
-- 对话记忆表
CREATE TABLE advisor_memories (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id),
  content TEXT NOT NULL,           -- 对话摘要
  embedding vector(1024),          -- BGE-M3向量
  memory_type TEXT,               -- 'routine_change', 'skin_issue', 'product_review', 'general'
  importance INT DEFAULT 1,       -- 1-5，重要对话更高权重
  created_at TIMESTAMPTZ DEFAULT now()
);

-- 定期总结：每50轮对话，调用DeepSeek总结一次
-- 压缩旧对话，节省token和存储
CREATE TABLE advisor_summaries (
  user_id UUID PRIMARY KEY,
  summary_text TEXT,               -- "用户从3月到6月从混干转为混油，
                                   --  对烟酰胺耐受良好，多次回购XX精华..."
  conversation_range_start INT,   -- 从第几轮开始
  conversation_range_end INT,
  embedding vector(1024),
  updated_at TIMESTAMPTZ
);
```

**对话压缩策略（控制成本）：**

```
对话轮次   处理方式
────────────────────────────────────
第1-10轮   全部保留原文
第11-50轮  每10轮做一次小结，原文只保留最近10轮
第50+轮    生成总体摘要，只保留最近20轮原文 + 3个阶段性摘要
           （类似 LangChain 的 ConversationSummaryBufferMemory，
             但自己实现，50行代码）
```

### 4.4 AI社区内容总结

**用户场景：** 社区里某个产品有200条用户评价 → AI自动生成"社区口碑总结"

**实现（最简单的一个功能）：**

```typescript
// 触发时机：产品页被访问 + 缓存过期(6小时)
async function generateProductSummary(productId: string) {
  // 1. 查缓存
  const cached = await supabase
    .from('ai_product_summaries')
    .select('*')
    .eq('product_id', productId)
    .gt('updated_at', new Date(Date.now() - 6*3600000))
    .single();
  if (cached) return cached;

  // 2. 拉取该产品的社区评价
  const reviews = await supabase
    .from('community_posts')
    .select('content, skin_type, rating, tags')
    .eq('product_id', productId)
    .order('helpful_count', { ascending: false })
    .limit(50);

  // 3. 调LLM生成总结
  const summary = await callDeepSeek(`
    以下是${productName}的${reviews.length}条真实用户评价。
    请生成一个150字以内的口碑总结：
    1. 大多数用户认为的优点（频次最高的正面评价）
    2. 常见抱怨（频次最高的问题）
    3. 适合/不适合的肤质类型
    4. 整体推荐度(1-10分)

    用户评价数据：
    ${JSON.stringify(reviews)}
  `, { temperature: 0.3 }); // 低温度保证一致性

  // 4. 存入缓存
  await supabase.from('ai_product_summaries').upsert({
    product_id: productId,
    summary,
    updated_at: new Date()
  });

  return summary;
}
```

**成本：** 每个产品每6小时才调用一次，热门产品100个×每天4次=400次调用×¥0.003=¥1.2/天。

---

## 五、数据管道设计

### 5.1 数据流全景

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ 药监局备案   │    │ 品牌官网     │    │ 用户拍照上传  │
│ (爬虫)       │    │ (OCR/API)    │    │ (众包)       │
└──────┬───────┘    └──────┬───────┘    └──────┬───────┘
       │                   │                   │
       └───────────────────┼───────────────────┘
                           ▼
               ┌───────────────────────┐
               │    ETL Edge Function   │
               │   (每周自动运行)       │
               │                       │
               │  1. 解析+结构化       │
               │  2. 去重+合并        │
               │  3. 成分→评分匹配    │
               │  4. 生成Embedding     │
               └───────────┬───────────┘
                           ▼
               ┌───────────────────────┐
               │   Supabase PostgreSQL │
               │                       │
               │  products (产品主表)   │
               │  ingredients (成分百科)│
               │  product_ingredients   │
               │  product_embeddings    │
               │  (pgvector)           │
               └───────────────────────┘
```

### 5.2 ETL 实现（定时Edge Function）

```typescript
// Supabase Edge Function: etl_weekly.ts
// 通过 Supabase Cron 每周日凌晨3点触发

import { createClient } from 'npm:@supabase/supabase-js@2';

Deno.serve(async () => {
  const supabase = createClient(
    Deno.env.get('SUPABASE_URL')!,
    Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!
  );

  // 1. 从药监局公开数据源拉取最新备案产品
  const newProducts = await fetchNMPAData();

  // 2. 批量去重、结构化
  for (const product of newProducts) {
    const { data: existing } = await supabase
      .from('products')
      .select('id')
      .eq('filing_number', product.filing_number)
      .single();

    if (existing) continue; // 已存在，跳过

    // 3. 解析成分列表 → 匹配成分百科 → 计算安全评分
    const parsedIngredients = product.ingredients.map(ing => {
      const match = ingredientLookup[ing.name]; // 本地内存查表
      return {
        ...ing,
        safety_score: match?.safety_score ?? null,
        acne_risk: match?.acne_risk ?? null,
        efficacy_tags: match?.efficacy_tags ?? [],
      };
    });

    // 4. 入库
    const { data: inserted } = await supabase
      .from('products')
      .insert({
        name: product.name,
        brand: product.brand,
        filing_number: product.filing_number,
        ingredients_json: parsedIngredients,
        source: 'nmpa',
      })
      .select('id')
      .single();

    // 5. 生成Embedding（异步批处理）
    await queueEmbeddingJob(inserted.id, product);
  }

  return new Response(JSON.stringify({ processed: newProducts.length }), {
    headers: { 'Content-Type': 'application/json' },
  });
});
```

### 5.3 Embedding 生成（批处理）

```typescript
// 用 BGE-M3 本地生成 embedding，不花钱
// 如果本地没有GPU，先用 text-embedding-3-small API（¥0.02/1M tokens）

async function generateProductEmbedding(product: Product) {
  // 把产品的关键信息拼接成一段文本
  const textToEmbed = [
    product.name,
    product.brand,
    product.category,
    product.ingredients.slice(0, 20).map(i => i.name).join(' '),
    product.ingredients.map(i => i.efficacy_tags).flat().join(' '),
  ].join(' | ');

  // 方案A: 本地BGE-M3（推荐，有GPU时切换）
  // const embedding = await bgeModel.encode(textToEmbed);

  // 方案B: API（起步阶段）
  const embedding = await openai.embeddings.create({
    model: 'text-embedding-3-small', // ¥0.02/1M tokens ≈ 几乎免费
    input: textToEmbed,
  });

  await supabase.from('product_embeddings').upsert({
    product_id: product.id,
    embedding: embedding.data[0].embedding,
  });
}
```

---

## 六、开发落地路线图

### 6.0 里程碑总览

每个里程碑对应 `docs/milestones/` 中的一个文件，完成后打 Git tag。

| 里程碑 | 时间 | 目标 | Git Tag | 交付物 |
|---|---|---|---|---|
| **M1** | Week 1-2 | 基础架子搭建 | `v0.0.1` | 项目骨架+Auth |
| **M2** | Week 3-4 | 成分查询 MVP | `v0.1.0` | 扫码查成分 |
| **M3** | Week 5-6 | AI 功能接入 | `v0.2.0` | AI推荐+顾问 |
| **M4** | Week 7-8 | 社交功能 | `v0.3.0` | Feed+笔记 |
| **M5** | Week 9-12 | 打磨上架 | `v1.0.0` | App Store 上线 |

### 6.1 总分阶段

```
Week 1-2     Week 3-4     Week 5-6     Week 7-8     Week 9-12
   │            │            │            │            │
   ▼            ▼            ▼            ▼            ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────────┐
│基础架子│ │成分查询│ │AI功能  │ │社交功能│ │打磨+上架   │
│搭建    │ │+数据库 │ │接入    │ │+Feed   │ │            │
└────────┘ └────────┘ └────────┘ └────────┘ └────────────┘
```

### 6.2 每周详细计划

#### Week 1-2：基础设施（全程用Cursor+AI辅助编码）

| 天 | 任务 | AI工具 | 产出 |
|---|---|---|---|
| 1-2 | `flutter create` + GitHub仓库 | Cursor | 项目骨架 |
| 3-4 | Supabase项目创建 + Auth(手机验证码登录) | Cursor+Supabase文档 | 用户能注册登录 |
| 5-7 | 底部导航+4个Tab页面骨架 | Cursor Composer | 能切换页面的APP |
| 8-10 | 产品数据模型设计 + 手工录入100款产品 | Cursor+Supabase Dashboard | 数据库有真数据 |
| 11-14 | 产品搜索+详情页（展示成分列表） | Cursor Agent | 能搜、能看成分 |

#### Week 3-4：成分查询核心体验

| 天 | 任务 | 关键AI调用 |
|---|---|---|
| 15-17 | 条码扫描功能（flutter_barcode_scanning） | 端侧，¥0 |
| 18-20 | 成分表OCR识别（百度OCR集成） | 百度OCR，免费额度 |
| 21-22 | AI成分解读按钮（首次调用DeepSeek） | DeepSeek，¥0.002/次 |
| 23-24 | 产品对比功能（选2-3款并排显示成分） | 规则引擎，¥0 |
| 25-28 | 搜索优化 + 本地SQLite缓存 | ¥0 |

**第4周结束产出：** 一个能扫码查成分、看AI解读、对比产品的MVP。发给内测群。

#### Week 5-6：AI功能接入

| 天 | 任务 | 关键实现 |
|---|---|---|
| 29-31 | 肤质问卷（用户初次使用填一次） | 纯前端，¥0 |
| 32-35 | AI产品推荐（向量检索+规则+LLM解释） | pgvector+DeepSeek |
| 36-38 | AI护肤顾问对话界面（流式SSE） | DeepSeek+记忆系统 |
| 39-42 | 所有AI调用的语义缓存层 | 减少80% API成本 |

**第6周结束产出：** AI推荐+AI顾问可用。发给内测群验证核心价值。

#### Week 7-8：社交功能

| 天 | 任务 | 关键实现 |
|---|---|---|
| 43-45 | 笔记发布（图文+关联产品+标签） | Supabase Storage存图 |
| 46-48 | Feed流（按时间/肤质分组） | Supabase Realtime |
| 49-50 | 点赞/评论/收藏 | 实时同步 |
| 51-54 | AI自动生成产品口碑总结 | DeepSeek，每6h更新 |
| 55-56 | 内容审核（敏感词+图片审核） | 本地正则+百度API |

**第8周结束产出：** 完整社交功能可用。开始邀请第二批内测用户。

#### Week 9-12：打磨 + 上架

| 天 | 任务 |
|---|---|
| 57-63 | 性能优化（首屏加载<2s，离线可用） |
| 64-70 | UI细节打磨（根据内测反馈） |
| 71-77 | 隐私政策+用户协议+备案准备 |
| 78-84 | App Store + 各大安卓市场上架 |

---

## 七、成本控制与优化

### 7.1 AI调用月成本预估

假设DAU=1,000时的月AI调用成本：

| AI功能 | 每用户日均调用 | 日均总调用 | 单价 | 日成本 | 月成本 |
|---|---|---|---|---|---|
| AI成分解读 | 0.5次（50%缓存命中） | 250次 | ¥0.003 | ¥0.75 | ¥23 |
| AI产品推荐 | 1次（部分命中缓存） | 400次 | ¥0.005 | ¥2 | ¥60 |
| AI护肤顾问 | 0.3次（高价值用户） | 120次 | ¥0.01 | ¥1.2 | ¥36 |
| AI口碑总结 | 后台自动（每产品6h） | 133次 | ¥0.003 | ¥0.4 | ¥12 |
| **合计** | | | | **¥4.35/天** | **¥131/月** |

> DAU 10,000时月成本约¥1,310，DAU 100,000时约¥13,100——线性可控。

### 7.2 基础设施月成本

| 服务 | DAU < 5,000 | DAU 5,000-50,000 | DAU 50,000+ |
|---|---|---|---|
| Supabase | ¥0（免费） | ¥200/月（Pro） | ¥1,500/月（Team） |
| 百度OCR | ¥0（500次/天免费） | ¥100/月 | ¥500/月 |
| DeepSeek API | ¥100-200/月 | ¥500-1,500/月 | ¥3,000-8,000/月 |
| Embedding API | ¥10/月 | ¥50/月 | ¥200/月 |
| 域名 | ¥60/年 | ¥60/年 | ¥60/年 |
| **合计** | **¥120-220/月** | **¥900-2,100/月** | **¥5,300-10,300/月** |

### 7.3 成本优化清单（按优先级）

| 优先级 | 优化手段 | 预估节省 |
|---|---|---|
| P0 | **语义缓存** — 相同/相似查询共享结果 | 40%-60% |
| P0 | **热门产品AI解读预生成** — 提前算好Top 1000产品 | 额外20% |
| P1 | **端侧推理** — ML Kit测肤、OCR、关键词提取 | 额外10% |
| P1 | **对话压缩** — 长期对话定期摘要 | 额外15% |
| P2 | **本地BGE-M3** — Embedding不调API | ¥50-200/月 |
| P2 | **模型降级** — 简单任务用Qwen-Turbo(¥0.0003/1K) | 额外10% |

---

## 八、持续迭代机制

### 8.1 迭代友好架构的三个关键设计

**0. 完整项目结构（代码 + 文档 + Git）**

```
skinate/
├── app/lib/                # Flutter代码（见下方详细结构）
├── supabase/               # 数据库迁移 + Edge Functions
├── docs/                   # ← 所有产品文档
│   ├── prd/                #   需求描述（AI能读懂）
│   ├── spec/               #   技术方案（AI据此生成代码）
│   ├── milestones/         #   里程碑（项目进度锚点）
│   └── design/             #   设计参考
├── .git/                   # ← 版本管理（每次AI改代码前先commit）
└── README.md
```

**1. AI Prompt 与业务逻辑分离**

```
lib/
├── features/
│   ├── ingredient/       # 成分查询（纯规则，不依赖AI）
│   ├── recommendation/   # 产品推荐（向量检索+规则+AI解释）
│   ├── advisor/          # AI顾问（依赖LLM）
│   └── community/        # 社区功能（不依赖AI）
├── ai/
│   ├── prompts/          # ⚡ 所有Prompt集中管理
│   │   ├── ingredient_analysis.txt
│   │   ├── product_recommendation.txt
│   │   ├── advisor_system.txt
│   │   └── community_summary.txt
│   ├── router.ts         # AI路由逻辑
│   └── cache.ts          # 语义缓存
└── core/
    ├── database/         # 数据访问层
    └── models/           # 数据模型
```

**为什么要这样：** 改Prompt不需要改业务代码 → 非技术人员也能调 → 快速实验不同Prompt效果。

**2. AI模型可替换（Adapter模式）**

```dart
// lib/ai/llm_adapter.dart
abstract class LLMAdapter {
  Future<String> chat(String systemPrompt, String userMessage, {double? temperature});
  Future<String> chatStream(String systemPrompt, String userMessage);  // 流式
}

class DeepSeekAdapter implements LLMAdapter { ... }
class QwenAdapter implements LLMAdapter { ... }
class ClaudeAdapter implements LLMAdapter { ... }
```

**为什么要这样：** 哪天DeepSeek涨价，改一行配置切到Qwen，业务代码零改动。

**3. 功能开关（Feature Flag）**

```sql
CREATE TABLE feature_flags (
  name TEXT PRIMARY KEY,
  enabled BOOLEAN DEFAULT false,
  rollout_percentage INT DEFAULT 0,  -- 0-100，灰度发布
  updated_at TIMESTAMPTZ
);
```

新AI功能先给5%用户开放 → 观察反馈和数据 → 逐步放量 → 确认OK后全量。

### 8.2 迭代流程（每两周一个Cycle）

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│ 周一      │    │ 周二-周四 │    │ 周五      │    │ 下周一    │
│ 看数据    │    │ 开发     │    │ 内测发布  │    │ 回顾+计划 │
│ 定方向    │    │          │    │           │    │           │
└──────────┘    └──────────┘    └──────────┘    └──────────┘
     ↑                                               │
     └───────────────────────────────────────────────┘
```

**周一"看数据"检查清单：**
- 各AI功能调用量/成本/缓存命中率（从Edge Function日志拉）
- 用户对AI推荐的反馈（推荐后有没有点"不准确"）
- AI顾问对话留存率（用户聊一轮就跑了vs聊了10轮）
- 社区内容质量和AI总结点击率

### 8.3 Prompt版本管理与A/B测试

```
prompts/
├── ingredient_analysis/
│   ├── v1.txt          # 当前线上版本
│   ├── v2_test.txt     # 正在A/B测试的版本
│   └── changelog.md    # 改了啥、预期效果
```

**A/B测试实现（5行代码）：**

```typescript
function getPrompt(taskType: string, userId: string) {
  const bucket = hashCode(userId) % 100; // 0-99
  if (bucket < 10) {
    return PROMPTS_V2[taskType];  // 10%用户用新Prompt
  }
  return PROMPTS_V1[taskType];    // 90%用户用旧Prompt
}
```

一周后对比两组数据（用户留存、推荐点击率、"不准确"反馈率）→ V2更好就全量切V2。

---

## 九、附录：关键代码模式

### 9.1 AI调用基础封装

```dart
// lib/ai/ai_service.dart
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:supabase_flutter/supabase_flutter.dart';

class AIService {
  static const _deepseekUrl = 'https://api.deepseek.com/v1/chat/completions';
  static const _cacheTable = 'ai_cache';

  final _supabase = Supabase.instance.client;

  /// 带缓存的AI调用
  Future<String> chat({
    required String systemPrompt,
    required String userMessage,
    double temperature = 0.7,
  }) async {
    // 1. 检查缓存
    final cacheKey = _hashContent('$systemPrompt|$userMessage');
    final cached = await _supabase
        .from(_cacheTable)
        .select('response')
        .eq('cache_key', cacheKey)
        .maybeSingle();

    if (cached != null) return cached['response'];

    // 2. 调用DeepSeek
    final response = await http.post(
      Uri.parse(_deepseekUrl),
      headers: {
        'Authorization': 'Bearer ${Env.deepseekApiKey}',
        'Content-Type': 'application/json',
      },
      body: jsonEncode({
        'model': 'deepseek-chat',
        'messages': [
          {'role': 'system', 'content': systemPrompt},
          {'role': 'user', 'content': userMessage},
        ],
        'temperature': temperature,
        'max_tokens': 512,
      }),
    );

    final result = jsonDecode(response.body);
    final content = result['choices'][0]['message']['content'];

    // 3. 存入缓存（异步，不等）
    unawaited(_supabase.from(_cacheTable).insert({
      'cache_key': cacheKey,
      'response': content,
      'created_at': DateTime.now().toIso8601String(),
    }));

    return content;
  }

  String _hashContent(String content) {
    // 简单hash，生产环境用crypto
    return content.hashCode.toString();
  }
}
```

### 9.2 流式对话（AI顾问用）

```dart
// lib/features/advisor/advisor_provider.dart
import 'dart:async';

class AdvisorProvider {
  Stream<String> chatStream(String userMessage, String userProfile) async* {
    final client = http.Client();
    final request = http.Request('POST', Uri.parse(Env.deepseekUrl));
    request.headers.addAll({
      'Authorization': 'Bearer ${Env.deepseekApiKey}',
      'Content-Type': 'application/json',
      'Accept': 'text/event-stream',
    });
    request.body = jsonEncode({
      'model': 'deepseek-chat',
      'stream': true,  // 开启流式
      'messages': [
        {'role': 'system', 'content': advisorSystemPrompt(userProfile)},
        {'role': 'user', 'content': userMessage},
      ],
      'max_tokens': 256,
    });

    final response = await client.send(request);
    // 解析SSE流
    await for (final chunk in response.stream.transform(utf8.decoder)) {
      for (final line in chunk.split('\n')) {
        if (line.startsWith('data: ') && line != 'data: [DONE]') {
          final data = jsonDecode(line.substring(6));
          final content = data['choices'][0]['delta']['content'];
          if (content != null) yield content;  // 逐字返回给UI
        }
      }
    }
    client.close();
  }
}
```

### 9.3 pgvector 产品搜索（SQL）

```sql
-- 这可能是整个APP最重要的SQL函数
-- 根据用户肤质描述，找到最匹配的产品

CREATE OR REPLACE FUNCTION find_products_by_skin_profile(
  p_user_id UUID,
  p_limit INT DEFAULT 20
) RETURNS TABLE(
  product_id UUID,
  product_name TEXT,
  brand TEXT,
  match_score FLOAT,
  match_reasons TEXT[]
) AS $$
DECLARE
  v_profile TEXT;
  v_embedding vector(1024);
BEGIN
  -- 获取用户肤质描述
  SELECT
    skin_type || ' ' || concerns || ' ' || COALESCE(allergies, '')
  INTO v_profile
  FROM user_skin_profiles
  WHERE user_id = p_user_id;

  -- 向量化
  -- (实际embedding调用在应用层，这里简写)
  -- v_embedding := embed(v_profile);

  -- 向量相似搜索 + 规则过滤
  RETURN QUERY
  SELECT
    p.id,
    p.name,
    p.brand,
    (1 - (pe.embedding <=> v_embedding)) AS match_score,
    ARRAY[]::TEXT[] AS match_reasons
  FROM product_embeddings pe
  JOIN products p ON p.id = pe.product_id
  -- 排除含用户过敏成分的产品
  WHERE NOT EXISTS (
    SELECT 1 FROM product_ingredients pi
    JOIN ingredients i ON i.id = pi.ingredient_id
    WHERE pi.product_id = p.id
      AND i.name = ANY(
        SELECT unnest(string_to_array(u.allergies, ','))
        FROM user_skin_profiles u
        WHERE u.user_id = p_user_id
      )
  )
  ORDER BY pe.embedding <=> v_embedding
  LIMIT p_limit;
END;
$$ LANGUAGE plpgsql STABLE;
```

---

## 十、你现在就可以开始的五个动作

| 顺序 | 动作 | 时间 | 产出 |
|---|---|---|---|
| **1** | 按 0.1 节的文件夹结构，在本地建好 `app/` `docs/prd/` `docs/spec/` `docs/milestones/` 目录 | 10分钟 | 空文件夹结构就绪 |
| **2** | `git init` + 创建 GitHub 私有仓库 + 写好 `.gitignore` | 10分钟 | 版本管理就绪 |
| **3** | 打开 [supabase.com](https://supabase.com) 注册免费账号，创建一个新项目 | 15分钟 | 后端就绪 |
| **4** | 写第一个 PRD 文件：`docs/prd/prd_v1_ingredient.md`（参考 0.2 节模板，描述成分查询功能要做什么） | 30分钟 | 需求文档化 |
| **5** | 把 PRD 喂给 Cursor，让它生成 Spec 初稿 + Flutter 项目骨架代码 | 30分钟 | 可运行的 MVP 骨架 |

> **五个动作做完，你就有了：** 清晰的文件夹结构 + Git版本管理 + 后端服务 + 一份AI能读懂的需求文档 + 可运行的项目骨架。这一切在今天下午就能完成，花费 ¥0。

---

> **这个架构的核心思想：** AI不是魔法，而是一个可替换的零件。今天用DeepSeek，明天可以换Qwen；今天用API，量大了可以换本地模型。关键是数据库结构（成分百科+产品+embedding）是你的核心资产，AI只是它上面的一个接口。
>
> **用这个架构，一个独立开发者可以在12周内完成从零到上架的全过程，月运营成本控制在¥200以内。**
