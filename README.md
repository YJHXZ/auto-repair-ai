# Auto Repair AI

面向汽修门店的 **AI 智能问答 + 工单闭环管理系统**，基于 FDE 架构设计，支持私有化部署。

## 功能特性

- **AI 智能问答**：车主通过小程序描述故障，AI 基于维修知识库给出标准化维修方案
- **工单管理**：未知故障自动生成工单，门店在线管理工单全生命周期
- **知识库沉淀**：对话数据自动入库，人工审核后增量更新，知识持续迭代
- **多端部署**：小程序（微信/H5）+ Web 管理后台 + 后端 API
- **私有化部署**：本地部署，数据本地留存，适配门店内网环境

## 技术架构

| 模块 | 技术栈 |
|------|--------|
| 后端 API | Python / FastAPI / Milvus（向量检索）/ RAG |
| 管理后台 | Vue 3 / Vite |
| 移动端 | UniApp（微信/H5） |
| LLM | 百度千帆 |

## 项目结构

```
├── backend/          # 后端 FastAPI 服务
│   ├── routers/      # API 路由
│   ├── services/     # 业务逻辑
│   ├── core/         # RAG、LLM、向量检索核心
│   ├── models/       # 数据库模型
│   ├── config/       # 配置文件
│   └── main.py       # 入口
├── admin/            # Vue 3 管理后台
├── car-repair-ai/    # UniApp 小程序
├── .env.example      # 环境变量模板
└── PRD.md            # 产品需求文档
```

## 快速开始

### 1. 后端启动

```bash
cd backend
pip install -r requirements.txt
cp ../.env.example .env    # 按实际配置修改
python main.py
```

### 2. 管理后台

```bash
cd admin
npm install
npm run dev
```

### 3. 小程序

```bash
cd car-repair-ai
npm install
npm run dev:h5              # H5 模式
npm run dev:mp-weixin       # 微信小程序模式
```

## 环境要求

- Python 3.11+
- Node.js 18+
- Milvus（向量数据库）
- 百度千帆 API Key

## License

MIT