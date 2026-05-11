from app.schemas.collect_task import CollectTaskItem


def collect_social_text(task: CollectTaskItem) -> dict:
    return {
        "source": task.source,
        "query": task.query,
        "status": "not_implemented",
        "message": "社交文本采集/导入接口待接入，当前项目阶段先生成采集任务。",
    }
