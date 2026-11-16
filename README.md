# Auto Repair AI

面向汽修门店的 AI 智能问答 + 工单闭环管理系统，目标是让车主在描述故障后，能快速获得标准化维修建议，并将未解决问题转成门店工单进行跟踪。

> 当前版本属于“本地原型/可演示项目”，核心能力已落地：FastAPI 后端、SQLite 数据管理、RAG 关键词检索、工单流转、后台管理页与小程序入口。后续若继续扩展，可作为产品原型上云或升级成真正的企业级知识库系统。

## 项目现状

已实现：
- 后端 API：FastAPI
- 数据存储：SQLite
- 知识库：本地知识条目 + 关键词检索
- AI 问答：结合知识库检索与 LLM 返回答案
- 工单管理：创建、状态更新、完成工单
- 管理后台：Vue 3 + Vite
- 小程序端：UniApp

规划中 / 可扩展：
- 向量数据库（Milvus / Milvus Lite）接入
- 更强的语义召回和多轮上下文增强
- 更完整的身份认证、权限控制和审计日志
- 最终落地的生产级知识库与数据治理能力

## 功能特性

- AI 智能问答：车主通过小程序描述故障，AI 根据维修知识库给出建议
- 工单管理：未知故障自动生成工单，门店在线管理工单全生命周期
- 知识库沉淀：对话数据自动入库，人工审核后增量更新，知识持续迭代
- 多端部署：小程序（微信/H5）+ Web 管理后台 + 后端 API
- 私有化部署：本地部署，数据本地留存，适配门店内网环境

## 技术架构

| 模块 | 技术栈 |
|------|--------|
| 后端 API | Python / FastAPI |
| 数据库 | SQLite |
| 检索逻辑 | 关键词匹配 + RAG 流程 |
| 管理后台 | Vue 3 / Vite |
| 移动端 | UniApp（微信/H5） |
| LLM | 百度千帆 / SenseNova |

## 项目结构

```text
├── backend/          # 后端 FastAPI 服务
│   ├── routers/      # API 路由
│   ├── services/     # 业务逻辑
│   ├── core/         # RAG、LLM、知识检索核心
│   ├── models/       # 数据模型
│   ├── config/       # 配置文件
│   └── main.py       # 入口
├── admin/            # Vue 3 管理后台
├── car-repair-ai/    # UniApp 小程序
├── .env.example      # 环境变量模板
├── PRD.md            # 产品需求文档
├── README.md         # 项目说明
└── 启动后端.bat      # Windows 启动脚本
```

## 快速开始

### 1. 环境变量

复制 `.env.example` 为 `.env`，并配置实际值：

```bash
cp .env.example .env
```

支持以下变量名：

```bash
QIANFAN_ACCESS_KEY
QIANFAN_SECRET_KEY
ERNIE_ACCESS_KEY
ERNIE_SECRET_KEY
SENSENOVA_API_KEY
```

说明：代码会优先读取 `ERNIE_*`，如果为空则回退到 `QIANFAN_*`，这样可以兼容不同配置方式。

### 2. 后端启动

```bash
cd backend
pip install -r requirements.txt
python main.py
```

### 3. 管理后台

```bash
cd admin
npm install
npm run dev
```

### 4. 小程序

```bash
cd car-repair-ai
npm install
npm run dev:h5              # H5 模式
npm run dev:mp-weixin       # 微信小程序模式
```

## 环境要求

- Python 3.11+
- Node.js 18+
- 可访问百度千帆或 SenseNova API
- 本地数据目录：`backend/data/`

## 注意事项

- 当前版本的知识库检索依赖本地 SQLite 数据和关键词规则，适合在原型阶段快速演示。
- 如果你准备上生产环境，建议进一步接入 Milvus 或其它向量数据库，并补充真实用户身份认证与权限控制。
- 如果未配置模型秘钥，AI 问答可能返回 "系统暂时不可用，请稍后重试。"

## License

MIT
