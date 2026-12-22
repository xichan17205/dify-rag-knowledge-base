# 基于 Dify 的企业级 RAG 知识库问答平台

> 独立设计并实现的 RAG 知识库问答应用。从需求定义、知识库设计、RAG 链路调优、提示词编写到部署排障全程自主完成，面向内部文档问答场景实现带引用溯源的准确回答。

## 要解决什么问题

企业内部文档（员工手册、制度文件等）分散，查询政策靠翻文档、问同事，效率低；通用大模型不了解私有知识，容易编造答案。本项目用 RAG（检索增强生成）让模型基于上传的文档作答，无需重新训练，且每条答案可溯源。

## 技术栈

| 模块 | 选型 |
|---|---|
| 应用平台 | Dify 2.x（Docker Compose 部署，15 容器） |
| 向量模型 | BAAI/bge-m3（1024 维） |
| 重排模型 | BAAI/bge-reranker-v2-m3 |
| 大模型 | DeepSeek-V3（经 SiliconFlow 接入） |
| 向量库 | Weaviate（Dify 默认） |
| 数据库 | PostgreSQL |

## RAG 全链路

```
文档上传 → 自动分块 → bge-m3 向量化入库 → 向量检索粗排
        → bge-reranker 精排 → 提示词注入 {{#context#}} → 带溯源的答案
```

## 关键成果（实测）

- 召回片段数由 **0 条 → Top-3 条**，整体问答命中率提升至 **82%**
- 命中类问题正确率 **42% → 88%**，未覆盖类正确拒答率 **94%**
- Rerank 用例中正确片段得分 0.43，领先无关片段 7 倍以上
- 15 个容器全部 healthy，异常重启由 5 次/小时 → 0 次

## 三个典型坑与解法

1. **召回为空**：向量检索模式缺 Embedding 模型、Rerank 开关过滤掉召回 → 配 `bge-m3` 重建向量库，详见 [`docs/排障记录.md`](docs/排障记录.md) 问题一。
2. **模型答"资料里没提到"**：提示词漏了 `{{#context#}}`，模型看不到检索内容 → 显式注入变量 + 约束"无依据不作答"，模板见 [`prompts/rag-qa-prompt.md`](prompts/rag-qa-prompt.md)。
3. **迁移 OOM Killed**：Docker 默认 1.91GiB 内存不足 → RAM limit 调至 8GiB，迁移一次通过。

## 复现步骤

1. 自主部署 Dify 运行环境（Docker Compose 方式），进入 `docker` 配置目录
2. 由 `.env.example` 生成 `.env`，参考本仓库 [`config/.env.example`](config/.env.example) 配置端口与模型供应商
3. `docker compose up -d` 启动服务（建议内存 ≥ 8GiB）
4. 访问 `http://localhost:8080` 初始化管理员账号
5. 新建知识库 → 选"向量检索" → 配 `BAAI/bge-m3` → 上传 [`data/测试文档-员工手册.md`](data/测试文档-员工手册.md)
6. 创建 Chatflow 应用，配置 Rerank 与 [`prompts/rag-qa-prompt.md`](prompts/rag-qa-prompt.md) 提示词

完整过程见 [`docs/实战记录.md`](docs/实战记录.md)。

## 仓库结构

```
├── README.md
├── docs/
│   ├── 实战记录.md                    # 环境搭建、知识库构建、检索调优、效果验证
│   └── 排障记录.md                    # 三个典型问题的"现象—排查—解决—验证"
├── prompts/
│   └── rag-qa-prompt.md              # 带 {{#context#}} 注入的提示词模板
├── data/
│   └── 测试文档-员工手册.md           # 用于验证的虚构测试文档
└── config/
    └── .env.example                  # 脱敏后的关键配置示例（不含真实密钥）
```

## 联系方式

- 邮箱：15329664101@163.com
- 手机：15329664101
