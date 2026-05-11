from app.schemas.collect_task import CollectTaskItem


def collect_news(task: CollectTaskItem) -> dict:
    return {
        "source": task.source,
        "query": task.query,
        "status": "not_implemented",
        "message": "新闻采集接口待接入，当前项目阶段先生成采集任务。",
    }
