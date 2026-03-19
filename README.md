# 股票分析推荐系统 (Recommend Stocks)

基于 AI Agent 的股票分析项目，通过读取 Excel 股票列表，获取实时行情与宏观行业信息，预测次日收益率并生成 PDF 分析报告。

---

## 项目结构

```
.
├── config/                     # 配置文件
│   └── agent_llm_config.json   # Agent 模型配置、系统提示词、工具列表
├── scripts/                    # 脚本
│   ├── setup.sh                # 依赖安装（uv/pip 双模式）
│   ├── local_run.sh            # 本地运行入口（flow/node/agent 模式）
│   ├── http_run.sh             # 启动 HTTP 服务
│   ├── load_env.py             # 加载 Coze 项目环境变量
│   ├── load_env.sh             # 环境变量加载脚本
│   └── pack.sh                 # 打包脚本
├── src/                        # 源代码
│   ├── main.py                 # 应用入口：FastAPI 服务、流程/节点执行
│   ├── agents/                 # Agent 定义
│   │   └── agent.py            # 股票分析 Agent（LangChain + LangGraph）
│   ├── tools/                  # 工具集
│   │   └── stock_tools.py      # 股票相关工具（读取、搜索、行情、报告生成）
│   ├── graphs/                 # 工作流图（本项目为 Agent 模式，此目录预留）
│   ├── storage/                # 存储层
│   │   ├── database/           # 数据库
│   │   │   ├── db.py           # PostgreSQL 连接
│   │   │   └── shared/         # 共享模型
│   │   ├── memory/             # 对话记忆
│   │   │   └── memory_saver.py # 记忆持久化（PostgreSQL / 内存）
│   │   └── s3/                 # 对象存储
│   │       └── s3_storage.py   # S3 兼容存储（Coze 存储）
│   └── utils/                  # 工具函数
│       └── file/               # 文件相关
├── .coze                       # Coze 平台部署配置
├── .env.example                # 环境变量示例
├── pyproject.toml              # Python 项目配置
├── requirements.txt            # pip 依赖（备用）
└── uv.lock                     # uv 锁文件
```

---

## 核心模块说明

### 1. Agent 与工具

| 模块 | 说明 |
|------|------|
| `src/agents/agent.py` | 使用 LangChain + LangGraph 构建股票分析 Agent，加载 `config/agent_llm_config.json` 中的模型配置与系统提示词 |
| `src/tools/stock_tools.py` | 股票分析工具集 |

**工具列表：**

| 工具 | 功能 |
|------|------|
| `read_stock_list` | 读取 Excel 股票列表 |
| `get_realtime_stock_data` | 获取实时行情（Tushare API） |
| `batch_collect_all_info` | 批量搜集宏观政策、行业动态 |
| `search_stock_info` | 搜索单只股票信息 |
| `search_macro_info` | 搜索宏观政策、经济数据 |
| `search_industry_info` | 搜索行业动态 |
| `generate_pdf_report` | 生成 PDF 分析报告 |
| `generate_excel_report` | 生成 Excel 数据报告 |

### 2. 入口与服务

| 模块 | 说明 |
|------|------|
| `src/main.py` | 主入口：支持 `http` / `flow` / `node` / `agent` 四种模式，提供 FastAPI 服务及 OpenAI 兼容接口 |

**HTTP 接口：**

| 接口 | 说明 |
|------|------|
| `POST /run` | 同步执行 |
| `POST /stream_run` | 流式执行 |
| `POST /cancel/{run_id}` | 取消任务 |
| `POST /node_run/{node_id}` | 单节点执行 |
| `POST /v1/chat/completions` | OpenAI Chat Completions 兼容 |
| `GET /health` | 健康检查 |
| `GET /graph_parameter` | 图参数 schema |

### 3. 存储层

| 模块 | 说明 |
|------|------|
| `storage/database/db.py` | PostgreSQL 连接，用于业务数据 |
| `storage/memory/memory_saver.py` | Agent 对话记忆持久化，优先 PostgreSQL，无配置时使用内存 |
| `storage/s3/s3_storage.py` | S3 兼容对象存储，支持 Coze 平台 |

---

## 环境变量配置

首次运行前，请复制 `.env.example` 为 `.env` 并填入所需配置。`.env` 已被 `.gitignore` 忽略。

```bash
cp .env.example .env
# 编辑 .env 填入你的 TUSHARE_TOKEN 等
```

| 变量 | 说明 |
|------|------|
| `TUSHARE_TOKEN` | Tushare API Token（必填，股票实时数据） |
| `COZE_WORKLOAD_IDENTITY_API_KEY` | Coze 平台 API Key（Coze 部署时使用） |
| `COZE_INTEGRATION_MODEL_BASE_URL` | 模型 API 地址（Coze 部署时使用） |
| `COZE_WORKSPACE_PATH` | 工作空间路径，默认 `/workspace/projects` |
| `PGDATABASE_URL` | PostgreSQL 连接串（可选，用于记忆持久化） |

---

## 运行方式

### 本地运行流程
```bash
bash scripts/local_run.sh -m flow
```

### 运行单个节点
```bash
bash scripts/local_run.sh -m node -n node_name
```

### 启动 HTTP 服务
```bash
bash scripts/http_run.sh -m http -p 5000
```

### 自定义输入
```bash
# JSON 输入
bash scripts/local_run.sh -m flow -i '{"text": "分析 stocks.xlsx"}'

# 纯文本输入
bash scripts/local_run.sh -m flow -i "你好"
```

---

## 技术栈

- **框架**: LangChain, LangGraph, FastAPI
- **LLM**: 通过 Coze 集成（doubao-seed 等）
- **数据**: Tushare（行情）, Coze Search（宏观/行业搜索）
- **存储**: PostgreSQL（可选）, S3 兼容存储

