import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any

import pandas as pd

from app.services.demand.parser import parse_demand_text


def parse_one(text: str) -> Dict[str, str]:
    """单条解析的包装函数，返回扁平字典（用于 Excel 列）"""
    if not text.strip():
        return {
            "B": "",
            "R": "",
            "S": "",
            "O": "",
            "E": "",
            "P": "",
        }
    parsed = parse_demand_text(text)
    return {
        "B": "；".join(parsed.B),
        "R": parsed.R,
        "S": parsed.S,
        "O": "；".join(parsed.O),
        "E": "；".join(parsed.E),
        "P": "；".join(parsed.P),
    }


def main() -> None:
    # ========== 固定文件路径配置 ==========
    input_path = Path("data/samples/sample_demands.xlsx")
    output_path = Path("data/samples/result.xlsx")
    text_column = "demand_text"          # 需求文本所在列名
    max_workers = 5                      # 并发线程数（可根据 API 限流调整）
    # ====================================

    if not input_path.exists():
        raise FileNotFoundError(f"输入文件不存在: {input_path}")

    df = pd.read_excel(input_path)
    if text_column not in df.columns:
        raise ValueError(f"找不到列: {text_column}，当前列为: {list(df.columns)}")

    texts = df[text_column].fillna("").astype(str).tolist()

    # 并发执行解析
    results: List[Dict[str, Any]] = [None] * len(texts)  # 保持顺序
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_idx = {
            executor.submit(parse_one, text): idx
            for idx, text in enumerate(texts)
        }
        for future in as_completed(future_to_idx):
            idx = future_to_idx[future]
            try:
                results[idx] = future.result()
            except Exception as e:
                print(f"[ERROR] 第 {idx+1} 条解析失败: {e}")
                results[idx] = {
                    "B": "",
                    "R": f"ERROR: {e}",
                    "S": "",
                    "O": "",
                    "E": "",
                    "P": "",
                }

    # 将结果转为 DataFrame 并合并
    result_df = pd.DataFrame(results)
    final_df = pd.concat([df, result_df], axis=1)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    final_df.to_excel(output_path, index=False)
    print(f"并发批量解析完成（{max_workers} 线程），输出: {output_path}")


if __name__ == "__main__":
    main()