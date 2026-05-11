import argparse
import csv
import json
import os
import sys
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional

from openai import OpenAI


# 城市治理知识库（对应论文中的 K）
# 用于需求补全与规范化的领域知识约束
GOVERNANCE_KNOWLEDGE_BASE: Dict[str, Any] = {
    "scenarios": [
        "交通治理", "市场监管", "市容环境", "公共安全",
        "社区服务", "生态环境", "教育文化", "卫生健康",
        "住房建设", "水务管理", "应急管理",
    ],
    "scenario_details": {
        "交通治理": {
            "departments": ["交警", "交通管理", "街道", "交通局", "路政", "市政"],
            "objects": ["道路", "路口", "学校周边", "地铁站周边", "停车场", "公交站", "高架桥", "隧道", "人行道"],
            "event_types": ["拥堵", "违停", "事故", "闯红灯", "秩序混乱", "道路施工", "交通管制"],
        },
        "市场监管": {
            "departments": ["市场监管", "街道", "城管", "物价局", "食药监", "商务局"],
            "objects": ["菜市场", "商超", "餐饮店", "摊点", "电商配送点", "农贸市场", "便利店"],
            "event_types": ["食品安全", "价格异常", "缺斤短两", "无证经营", "假冒伪劣", "卫生不达标"],
        },
        "市容环境": {
            "departments": ["城管", "街道", "环保局", "市政", "环卫"],
            "objects": ["小区", "街道", "公园", "河道", "建筑工地", "垃圾站"],
            "event_types": ["垃圾堆放", "噪音扰民", "占道经营", "乱搭乱建", "油烟污染"],
        },
        "公共安全": {
            "departments": ["公安", "消防", "街道", "应急管理", "住建"],
            "objects": ["小区", "学校", "商场", "工地", "娱乐场所", "老旧建筑"],
            "event_types": ["火灾隐患", "治安案件", "群体事件", "安全隐患", "设施损坏"],
        },
        "社区服务": {
            "departments": ["街道", "社区", "住建", "物业", "民政"],
            "objects": ["小区", "社区服务中心", "养老设施", "幼儿园", "活动中心"],
            "event_types": ["物业纠纷", "设施缺失", "服务投诉", "邻里矛盾"],
        },
        "生态环境": {
            "departments": ["环保局", "水务局", "城管", "街道", "林业"],
            "objects": ["河道", "公园", "工厂", "施工场地", "水源地", "绿地"],
            "event_types": ["污染排放", "垃圾倾倒", "水质污染", "空气污染", "生态破坏"],
        },
        "教育文化": {
            "departments": ["教育局", "文旅局", "街道", "市场监管"],
            "objects": ["学校", "培训机构", "图书馆", "文化场馆", "校园周边"],
            "event_types": ["校园安全", "违规办学", "设施不足", "文化活动管理"],
        },
        "卫生健康": {
            "departments": ["卫健委", "医院", "疾控", "街道", "医保"],
            "objects": ["医院", "诊所", "药店", "餐饮店", "公共场所"],
            "event_types": ["公共卫生", "医疗纠纷", "疫情防控", "食品药品安全"],
        },
        "住房建设": {
            "departments": ["住建", "街道", "城管", "规划局"],
            "objects": ["小区", "建筑工地", "老旧小区", "保障房", "物业"],
            "event_types": ["违章建筑", "房屋安全", "施工扰民", "设施老化", "房产纠纷"],
        },
        "水务管理": {
            "departments": ["水务局", "环保局", "街道", "市政"],
            "objects": ["河道", "排水管网", "污水处理厂", "湖泊", "水源地"],
            "event_types": ["水污染", "排水不畅", "洪涝", "供水问题"],
        },
        "应急管理": {
            "departments": ["应急管理", "消防", "公安", "街道", "卫健"],
            "objects": ["企业", "公共场所", "学校", "住宅区", "交通枢纽"],
            "event_types": ["安全事故", "自然灾害", "突发事件", "应急响应"],
        },
    },
    "sources": ["新闻媒体", "问政/政务留言", "社交文本", "政务热线", "信访平台"],
    "region_hierarchy": ["市级", "区级", "街道/乡镇", "社区/村"],
}

@dataclass
class StructuredDemand:
    B: List[str]
    R: str
    S: str
    O: List[str]
    E: List[str]
    P: List[str]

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
]


def build_prompt(user_text: str) -> str:
    examples_text = ""
    for ex in FEW_SHOT_EXAMPLES:
        examples_text += f"\n用户：{ex['user']}\n输出：{json.dumps(ex['output'], ensure_ascii=False)}\n"

    return f"""

你是城市治理需求结构化解析助手。请将用户输入的治理需求解析为结构化需求单元 D=(B,R,S,O,E,P)。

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
1. P（数据来源）只从 ["新闻媒体", "问政/政务留言", "社交文本", "政务热线", "信访平台"] 中选择
2. 如果文本提到"投诉""举报"，P 优先选"问政/政务留言"
3. B（业务部门）不要用"高校周边"这类非部门名称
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


def get_client(api_key: Optional[str] = None) -> OpenAI:
    final_key = api_key or os.getenv("DEEPSEEK_API_KEY")
    if not final_key:
        raise ValueError("未找到 DEEPSEEK_API_KEY。请先设置环境变量或通过 --api-key 传入。")
    return OpenAI(api_key=final_key, base_url="https://api.deepseek.com")
def call_deepseek(
    client: OpenAI,
    demand_text: str,
    model: str = "deepseek-v4-flash",
    temperature: float = 0.0,
) -> Dict[str, Any]:
    prompt = build_prompt(demand_text)
    response = client.chat.completions.create(
        model=model,
        temperature=temperature,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": "你只输出合法 JSON，不输出任何额外说明。",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
    )

    content = response.choices[0].message.content
    if not content:
        raise ValueError("模型返回为空，无法解析。")
    return json.loads(content)


def unique_keep_order(items: List[str]) -> List[str]:
    seen = set()
    result = []
    for item in items:
        if item and item not in seen:
            seen.add(item)
            result.append(item)
    return result


def normalize_result(raw: Dict[str, Any]) -> StructuredDemand:
    scenario = str(raw.get("S", "") or "").strip()
    region = str(raw.get("R", "") or "").strip()

    # 场景软校验：不在知识库中的场景也保留（后续补全阶段处理）
    if scenario and scenario not in GOVERNANCE_KNOWLEDGE_BASE["scenarios"]:
        pass  # 保留模型输出，不丢弃

    # 只做格式清洗，不做严格过滤（保留模型输出的所有值）
    departments = unique_keep_order([
        str(x).strip() for x in raw.get("B", []) if str(x).strip()
    ])
    objects = unique_keep_order([
        str(x).strip() for x in raw.get("O", []) if str(x).strip()
    ])
    event_types = unique_keep_order([
        str(x).strip() for x in raw.get("E", []) if str(x).strip()
    ])
    sources = unique_keep_order([
        str(x).strip() for x in raw.get("P", []) if str(x).strip()
    ])

    return StructuredDemand(
        B=departments,
        R=region,
        S=scenario,
        O=objects,
        E=event_types,
        P=sources,
    )


def build_completion_prompt(
    user_text: str,
    initial: StructuredDemand,
    empty_fields: List[str],
) -> str:
    """构建需求补全 prompt（对应论文中的 f2：治理知识库约束下的需求补全与规范化）"""
    initial_dict = asdict(initial)
    scenario = initial_dict.get("S", "") or ""
    if scenario and scenario in GOVERNANCE_KNOWLEDGE_BASE["scenario_details"]:
        # 只带已识别场景的知识，省 token
        knowledge_summary = {scenario: GOVERNANCE_KNOWLEDGE_BASE["scenario_details"][scenario]}
    else:
        # 没识别出场景，带全部（兜底）
        knowledge_summary = {}
        for s, details in GOVERNANCE_KNOWLEDGE_BASE["scenario_details"].items():
            knowledge_summary[s] = {
                "departments": details["departments"],
                "objects": details["objects"],
                "event_types": details["event_types"],
            }

    return f"""

你是城市治理需求补全助手。对第一轮解析结果中的空字段进行补全。

【字段定义】
- B（业务部门）：政府部门，如交警、城管、市场监管、街道
- R（行政区域）：地点名称
- S（治理场景）：治理场景分类
- O（治理对象）：具体治理对象
- E（事件类型）：具体事件
- P（数据来源）：只从 ["新闻媒体", "问政/政务留言", "社交文本", "政务热线", "信访平台"] 中选择

原始用户需求：
{user_text}

当前解析结果（部分字段为空，需要补全）：
{json.dumps(initial_dict, ensure_ascii=False, indent=2)}

当前空字段：{empty_fields}

【补全规则】
1. 只补全空字段，已有值不要修改
2. 对于 P（数据来源）：如果为空，选择最合理的来源
   - 提到"投诉""举报" → 选"问政/政务留言"
   - 提到"收集信息""舆情" → 选"新闻媒体"和"社交文本"
3. 对于 B（业务部门）：根据场景从知识库中选最相关的
4. 如果某字段确实无法合理推断，保留为空

【参考知识库（仅当前场景）】
{json.dumps(knowledge_summary, ensure_ascii=False, indent=2)}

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


def demand_completion(
    client: OpenAI,
    demand_text: str,
    initial: StructuredDemand,
    model: str = "deepseek-v4-flash",
    temperature: float = 0.1,
) -> StructuredDemand:
    """
    需求补全与规范化（论文中的 D* = f2(D0, K)）。
    对第一轮解析结果中的空字段，结合知识库 + 大模型进行补全。
    如果所有字段都已填，直接返回。
    """
    initial_dict = asdict(initial)
    empty_fields = [k for k, v in initial_dict.items() if not v or (isinstance(v, list) and not v)]

    if not empty_fields:
        return initial  # 全部已填，无需补全

    prompt = build_completion_prompt(demand_text, initial, empty_fields)

    try:
        response = client.chat.completions.create(
            model=model,
            temperature=temperature,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": "你只输出合法 JSON，不输出任何额外说明。",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
        )

        content = response.choices[0].message.content
        if not content:
            return initial

        completion = json.loads(content)

        # 合并补全结果到初始结果中
        merged = initial_dict.copy()
        for field in empty_fields:
            if field not in completion:
                continue
            val = completion[field]
            if not val:
                continue
            if isinstance(val, list):
                cleaned = unique_keep_order([
                    str(x).strip() for x in val if str(x).strip()
                ])
                if cleaned:
                    merged[field] = cleaned
            else:
                cleaned = str(val).strip()
                if cleaned:
                    merged[field] = cleaned

        result = StructuredDemand(**merged)

    except Exception as exc:
        print(f"[WARN] 需求补全失败，保留初始结果：{exc}", file=sys.stderr)
        result = initial

    # ========== 兜底：清理 P 字段中的垃圾值 ==========
    valid_sources = set(GOVERNANCE_KNOWLEDGE_BASE["sources"])
    clean_p = [s for s in result.P if s in valid_sources]
    if not clean_p and result.S:
        clean_p = list(valid_sources)[:3]  # 有场景但来源为空，给默认值
    elif not clean_p:
        clean_p = list(valid_sources)[:3]

    return StructuredDemand(
        B=result.B, R=result.R, S=result.S,
        O=result.O, E=result.E, P=clean_p,
    )


def parse_one(
    client: OpenAI,
    demand_text: str,
    model: str,
    temperature: float,
    enable_completion: bool = True,
) -> StructuredDemand:
    # f1: 第一轮解析——从文本中提取显式信息
    raw = call_deepseek(client, demand_text=demand_text, model=model, temperature=temperature)
    initial = normalize_result(raw)

    # f2: 对空字段进行知识库约束下的补全与规范化
    if enable_completion:
        completed = demand_completion(
            client, demand_text=demand_text, initial=initial,
            model=model, temperature=min(temperature + 0.1, 0.3),
        )
        return completed

    return initial


def parse_batch(
    client: OpenAI,
    input_csv: str,
    output_csv: str,
    model: str,
    temperature: float,
    text_column: str = "demand_text",
) -> None:
    with open(input_csv, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        raise ValueError("输入 CSV 为空。")
    if text_column not in rows[0]:
        raise ValueError(f"输入 CSV 中找不到列：{text_column}")

    fieldnames = list(rows[0].keys()) + ["B", "R", "S", "O", "E", "P"]
    parsed_rows: List[Dict[str, Any]] = []

    for idx, row in enumerate(rows, start=1):
        demand_text = (row.get(text_column) or "").strip()
        if not demand_text:
            parsed = StructuredDemand(B=[], R="", S="", O=[], E=[], P=[])
        else:
            try:
                parsed = parse_one(client, demand_text, model, temperature)
            except Exception as exc:
                parsed = StructuredDemand(
                    B=[],
                    R=f"ERROR: {exc}",
                    S="",
                    O=[],
                    E=[],
                    P=[],
                )
                print(f"[WARN] 第 {idx} 行解析失败：{exc}", file=sys.stderr)

        row["B"] = "；".join(parsed.B)
        row["R"] = parsed.R
        row["S"] = parsed.S
        row["O"] = "；".join(parsed.O)
        row["E"] = "；".join(parsed.E)
        row["P"] = "；".join(parsed.P)
        parsed_rows.append(row)

    with open(output_csv, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(parsed_rows)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="使用 DeepSeek V4 将城市治理自然语言需求解析为结构化需求单元 D=(B,R,S,O,E,P)。"
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="DeepSeek API Key；若不传则读取环境变量 DEEPSEEK_API_KEY。",
    )
    parser.add_argument(
        "--model",
        default="deepseek-v4-flash",
        help="DeepSeek 模型名，默认 deepseek-v4-flash。可改为 deepseek-v4-pro。",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.0,
        help="采样温度，默认 0.0。",
    )
    parser.add_argument(
        "--text",
        default=None,
        help="单条需求表达文本。",
    )
    parser.add_argument(
        "--input-csv",
        default=None,
        help="批量输入 CSV 路径。要求包含一列 demand_text。",
    )
    parser.add_argument(
        "--output-csv",
        default=None,
        help="批量输出 CSV 路径。",
    )
    parser.add_argument(
        "--text-column",
        default="demand_text",
        help="批量模式下的需求表达列名，默认 demand_text。",
    )
    return parser


def main() -> None:
    parser = build_arg_parser()
    args = parser.parse_args()

    client = get_client(args.api_key)

    if args.text:
        parsed = parse_one(
            client=client,
            demand_text=args.text,
            model=args.model,
            temperature=args.temperature,
        )
        print(json.dumps(asdict(parsed), ensure_ascii=False, indent=2))
        return

    if args.input_csv and args.output_csv:
        parse_batch(
            client=client,
            input_csv=args.input_csv,
            output_csv=args.output_csv,
            model=args.model,
            temperature=args.temperature,
            text_column=args.text_column,
        )
        print(f"批量解析完成，输出文件：{args.output_csv}")
        return

    parser.error("请提供 --text，或同时提供 --input-csv 和 --output-csv。")


if __name__ == "__main__":
    main()
