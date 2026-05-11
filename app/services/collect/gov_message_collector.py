from app.schemas.collect_task import CollectTaskItem


def collect_gov_messages(task: CollectTaskItem) -> dict:
    return {
        "source": task.source,
        "query": task.query,
        "status": "not_implemented",
        "message": "问政/政务留言采集接口待接入，当前项目阶段先生成采集任务。",
    }
