import json

from app.config.constants import GOVERNANCE_KNOWLEDGE_BASE


# 标准的 few-shot 示例，让模型理解每个字段的含义
FEW_SHOT_EXAMPLES = [
    {
        "user": "查看浦东新区学校周边拥堵问题",
        "output": {
            "B": ["交警", "街道"],
            "R": "浦东新区",
            "S": "交通治理",
            "O": ["学校周边", "道路"],
            "E": ["拥堵"],
            "P": ["新闻媒体", "社交文本"]
        }
    },
    {
        "user": "关注某区商超价格异常舆情",
        "output": {
            "B": ["市场监管", "物价局"],
            "R": "",
            "S": "市场监管",
            "O": ["商超"],
            "E": ["价格异常"],
            "P": ["新闻媒体", "社交文本"]
        }
    },
    {
        "user": "分析学校周边餐饮店食品安全投诉",
        "output": {
            "B": ["市场监管", "食药监"],
            "R": "",
            "S": "市场监管",
            "O": ["餐饮店", "学校周边"],
            "E": ["食品安全"],
            "P": ["问政/政务留言", "新闻媒体"]
        }
    },
]


def build_demand_parse_prompt(user_text: str) -> str:
    """
    第一轮解析 prompt（对应论文 f1：从文本中提取显式信息）。
    """
    examples_text = ""
    for ex in FEW_SHOT_EXAMPLES:
        examples_text += f"\n用户：{ex['user']}\n输出：{json.dumps(ex['output'], ensure_ascii=False)}\n"

    return f"""
请将用户输入的治理需求解析为结构化需求单元 D=(B,R,S,O,E,P)。

【字段定义（必须严格遵守）】
- B（业务部门）：负责该治理任务的政府部门，如交警、城管、市场监管、街道、环保局等
- R（行政区域）：文本中明确提到的地点，如浦东新区、北京市朝阳区；若未提到则填空字符串""
- S（治理场景）：治理任务所属场景，从以下分类中选择：
  {json.dumps(GOVERNANCE_KNOWLEDGE_BASE["scenarios"], ensure_ascii=False)}
- O（治理对象）：治理行为作用的具体对象，如道路、学校、商超、餐饮店、小区等
- E（事件类型）：治理任务关注的具体事件，如拥堵、违停、食品安全、价格异常等
- P（数据来源）：获取信息的主要渠道，只从以下中选择：
  ["新闻媒体", "问政/政务留言", "社交文本", "政务热线", "信访平台"]

【重要规则】
1. 对于 P（数据来源），如果文本提到了投诉、举报等，优先选"问政/政务留言"；如果是舆情、信息收集，优先选"新闻媒体"和"社交文本"
2. 对于 R（行政区域），如果文本中说"某区""某街道"，填空字符串""（不要填"某区"）
3. 对于 B（业务部门），参考知识库中的部门分类，不要用"高校周边"这类非部门名称
4. 每个字段只填合理值，不要自造分类

【参考示例】
{examples_text}
【输出格式】
{{
  "B": [],
  "R": "",
  "S": "",
  "O": [],
  "E": [],
  "P": []
}}

用户输入：
{user_text}
""".strip()


def get_knowledge_summary() -> dict:
    """从知识库中提取摘要，用于 completion prompt"""
    summary = {}
    for s, details in GOVERNANCE_KNOWLEDGE_BASE["scenario_details"].items():
        summary[s] = {
            "departments": details["departments"],
            "objects": details["objects"],
            "event_types": details["event_types"],
        }
    return summary


def build_demand_completion_prompt(
    user_text: str,
    initial: dict,
    empty_fields: list,
) -> str:
    """
    需求补全 prompt（对应论文 f2）。
    只带已检测场景的知识库，不塞全量，省 token。
    """
    scenario = initial.get("S", "") or ""
    if scenario and scenario in GOVERNANCE_KNOWLEDGE_BASE["scenario_details"]:
        # 只带已识别场景的知识，省 token
        relevant = {scenario: GOVERNANCE_KNOWLEDGE_BASE["scenario_details"][scenario]}
    else:
        # 没识别出场景，带全部（兜底）
        relevant = get_knowledge_summary()

    return f"""
你是城市治理需求补全助手。对第一轮解析结果中的空字段进行补全。

【字段定义（同第一轮）】
- B（业务部门）：政府部门，如交警、城管、市场监管、街道
- R（行政区域）：地点名称
- S（治理场景）：治理场景分类
- O（治理对象）：具体治理对象
- E（事件类型）：具体事件
- P（数据来源）：只从 ["新闻媒体", "问政/政务留言", "社交文本", "政务热线", "信访平台"] 中选择

原始用户需求：
{user_text}

当前解析结果：
{json.dumps(initial, ensure_ascii=False, indent=2)}

当前空字段：{empty_fields}

【补全规则】
1. 只补全空字段，已有值**不要修改**
2. 对于 P（数据来源）：如果为空，根据文本语义从 ["新闻媒体", "问政/政务留言", "社交文本", "政务热线", "信访平台"] 中选择最合理的
   - 提到"投诉"、"举报" → 选"问政/政务留言"
   - 提到"收集信息"、"舆情" → 选"新闻媒体"和"社交文本"
3. 对于 B（业务部门）：根据场景从知识库中选最相关的
4. 对于 O（治理对象）和 E（事件类型）：从文本中合理推断
5. 如果某字段确实无法合理推断，保留为空

【参考知识库（仅当前场景）】
{json.dumps(relevant, ensure_ascii=False, indent=2)}

输出格式：
{{
  "B": [],
  "R": "",
  "S": "",
  "O": [],
  "E": [],
  "P": []
}}
""".strip()


def build_raw_text_mapping_prompt(text: str, source_platform: str = "", publish_time: str = "") -> str:
    return f"""
你是城市治理采集结果需求归属识别助手。
请根据文本内容，将该文本映射为结构化归属结果。

参考场景分类：
{json.dumps(GOVERNANCE_KNOWLEDGE_BASE["scenarios"], ensure_ascii=False)}

字段要求：
- administrative_region：行政区域
- governance_scenario：治理场景
- governance_object：治理对象数组
- event_type：事件类型数组
- business_departments：业务部门数组

输出格式：
{{
  "administrative_region": "",
  "governance_scenario": "",
  "governance_object": [],
  "event_type": [],
  "business_departments": []
}}

来源平台：{source_platform}
发布时间：{publish_time}
原始文本：
{text}
""".strip()
