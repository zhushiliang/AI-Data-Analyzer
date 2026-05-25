# AI Data Analyzer

多 Agent 协作的智能数据分析系统，支持 CSV/JSON 数据上传、自动清洗、统计分析、可视化建议和报告生成。

## 架构

采用 **Supervisor-Worker 多 Agent 协作模式**，4 个专业 Agent 流水线式处理：

- **Data Cleaner** — 数据质量评估、缺失值/异常值检测
- **Analyzer** — 多维度统计分析、趋势识别、相关性挖掘
- **Visualizer** — 智能图表类型推荐、可视化方案生成
- **Reporter** — 综合报告生成、结论提炼、建议输出

## 技术栈

| 层级 | 技术 |
|------|------|
| LLM | Anthropic Claude API (streaming) |
| 后端 | FastAPI + SQLAlchemy + SSE |
| 前端 | React 18 + TypeScript + Vite |
| 样式 | Tailwind CSS (dark theme) |

## 快速启动

```bash
# 后端
cd backend
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-xxx
uvicorn main:app --reload

# 前端
npm install
npm run dev
```

## API

- `POST /api/data/upload` — 上传 CSV/JSON 数据
- `GET /api/data` — 获取所有数据集列表
- `GET /api/data/{id}` — 获取单个数据集详情
- `POST /api/analyze` — SSE 流式分析接口

## License

MIT
