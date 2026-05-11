# 研究内容一最小可运行系统

本项目用于实现论文“研究内容一：面向城市治理的需求驱动型多源舆情获取模型”的最小闭环，包括：

- 自然语言治理需求解析为结构化需求单元 `D=(B,R,S,O,E,P)`
- 基于结构化需求生成多源采集任务
- 对采集结果进行需求归属识别与结构化标注
- 通过 FastAPI 提供接口

## 一、安装依赖

```bash
pip install -r requirements.txt
```

## 二、配置 API Key

PowerShell:

```powershell
$env:DEEPSEEK_API_KEY="你的 DeepSeek API Key"
```

## 三、启动服务

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 四、主要接口

- `POST /api/demand/parse`
- `POST /api/demand/tasks`
- `POST /api/collect/map`

## 五、命令行脚本

单条需求解析：

```bash
python scripts/run_parse_demand.py --text "查看浦东新区学校周边拥堵问题"
```

生成采集任务：

```bash
python scripts/run_generate_tasks.py --text "关注某区商超价格异常舆情"
```

对采集结果做归属识别：

```bash
python scripts/run_map_demand.py --text "浦东新区某学校门口早高峰长期拥堵，家长反映通行困难。"
```

## 六、目录说明

- `app/services/demand/`：需求触点词表、需求解析、规范化、任务生成
- `app/services/classify/`：采集结果需求归属识别
- `app/services/llm/`：DeepSeek API 封装与提示词
- `app/api/routes/`：FastAPI 接口
- `scripts/`：命令行验证脚本
