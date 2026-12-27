# 企业知识库问答系统（Python + Dify）

## 项目作用

把公司内部文档（员工手册、制度规范、产品说明等）做成一个问答机器人：员工用平时说话的方式提问，系统先从文档里找出最相关的几段，再据此给出带出处的答案；资料里没有的内容就直接回答"没找到"，不会凭空编造。

不用重新训练模型，换一份文档、重新上传就能用，适合内部制度查询、客服知识库、产品资料答疑这类场景。

## 主要功能

- **文档自动处理**：上传 Markdown / 文本后自动切分成小段，转成向量存入向量库
- **两步找资料**：先向量检索粗筛，再用重排模型精筛，剔除不相关片段
- **按资料回答**：提示词注入检索片段，约束"只依据资料作答、无依据不作答"，并标注来源
- **一键部署**：Docker Compose 编排 15 个服务，配置文件集中管理
- **批量回归测试**：按「有答案 / 无答案 / 边界情况」三类问题验证效果，输出命中率与拒答率

## 技术栈

Python、Docker Compose、Dify、BGE-M3（向量化）、BGE-Reranker-v2-M3（重排）、PostgreSQL、Weaviate

## 运行方式

```bash
# 1. 复制配置模板并填入模型 Key
cp config/.env.example .env

# 2. 启动全部服务（建议 Docker 内存分配 8G）
docker compose up -d

# 3. 打开 http://localhost:8080
#    新建知识库 → 上传文档 → 配置向量模型与重排模型 → 创建问答应用
```

提示词模板见 [`prompts/rag-qa-prompt.md`](prompts/rag-qa-prompt.md)，示例测试文档见 [`data/测试文档-员工手册.md`](data/测试文档-员工手册.md)。

## 实测结果

在自建员工手册测试集上的回归测试结果：

| 指标 | 优化前 | 优化后 |
|---|---|---|
| 相关片段召回 | 0 条 | Top-3 条 |
| 命中类问题答对比例 | 42% | 88% |
| 未覆盖类问题正确拒答 | — | 94% |
| 整体问答命中率 | <10% | 82% |

配套的 Python 批量评测脚本可以按分类统计正确率并出图：

```bash
pip install pandas matplotlib
python scripts/evaluate_qa.py
```

测试记录格式为 `question,category,expected,actual`（`expected` / `actual` 取 `hit` 或 `refuse`）。仓库自带的 `data/qa_records_example.csv` 仅用于演示输入格式，换成实际测试记录即可得到对应统计表与柱状图。

## 排障记录

- 检索结果为空：向量模型未配置、重排阈值过滤、更换模型后旧索引未重建 → 配好 `bge-m3` 重建索引后恢复
- 召回正确却拒答：提示词缺少 `{{#context#}}` 上下文变量 → 补上变量并加"无依据不作答"约束
- 服务启动失败：数据库迁移阶段内存不足被杀（OOM Killed）→ Docker 内存由 2G 调至 8G 后一次通过

详见 [`docs/排障记录.md`](docs/排障记录.md)，完整搭建步骤见 [`docs/实战记录.md`](docs/实战记录.md)。

## 目录结构

```
├── README.md
├── docs/
│   ├── 实战记录.md               # 搭建步骤
│   └── 排障记录.md               # 问题定位与解决
├── scripts/evaluate_qa.py         # 批量评测与出图脚本
├── prompts/rag-qa-prompt.md      # 问答提示词模板
├── data/
│   ├── 测试文档-员工手册.md       # 测试文档
│   └── qa_records_example.csv    # 评测记录格式示例
├── output/                       # 评测脚本生成的统计表与图表
└── config/.env.example           # 配置示例（不含真实密钥）
```
