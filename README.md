# 项目结构说明

## 环境变量配置

首次运行前，请复制 `.env.example` 为 `.env` 并填入所需配置（如 Tushare Token 等）。`.env` 文件已被忽略，不会提交到版本库。

```bash
cp .env.example .env
# 编辑 .env 填入你的 TUSHARE_TOKEN 等
```

## 本地运行
## 运行流程
bash scripts/local_run.sh -m flow

## 运行节点
bash scripts/local_run.sh -m node -n node_name

# 启动HTTP服务
bash scripts/http_run.sh -m http -p 5000

