# ============================================================
# 城市治理知识库（论文中的 K）
# ============================================================

# 覆盖 11 类治理场景的业务部门、治理对象、事件类型
GOVERNANCE_KNOWLEDGE_BASE = {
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
    "task_templates": {
        "新闻媒体": "{region} {object} {event_type}",
        "问政/政务留言": "{region} {event_type} {object}",
        "社交文本": "{landmark_or_region} {event_type} {object_variant}",
    },
}

# 扁平化兼容结构：让依赖旧字段的代码（GOVERNANCE_SCHEMA["departments"] 等）继续可用
_GOVERNANCE_SCHEMA_FLAT = {
    "scenarios": list(GOVERNANCE_KNOWLEDGE_BASE["scenarios"]),
    "departments": {
        s: d["departments"]
        for s, d in GOVERNANCE_KNOWLEDGE_BASE["scenario_details"].items()
    },
    "objects": {
        s: d["objects"]
        for s, d in GOVERNANCE_KNOWLEDGE_BASE["scenario_details"].items()
    },
    "event_types": {
        s: d["event_types"]
        for s, d in GOVERNANCE_KNOWLEDGE_BASE["scenario_details"].items()
    },
    "sources": list(GOVERNANCE_KNOWLEDGE_BASE["sources"]),
    "task_templates": dict(GOVERNANCE_KNOWLEDGE_BASE["task_templates"]),
}

GOVERNANCE_SCHEMA = _GOVERNANCE_SCHEMA_FLAT
