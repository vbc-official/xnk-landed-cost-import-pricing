#!/usr/bin/env python3
"""Python runner and input validator for xnk-landed-cost-import-pricing."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "260",
  "slug": "xnk-landed-cost-import-pricing",
  "title": "Tính giá vốn hàng nhập khẩu về kho (Landed Cost) và định giá bán",
  "description": "Xây dựng bảng tính tổng giá vốn hàng nhập khẩu về đến kho (Total Landed Cost) bao gồm giá mua, cước vận tải, bảo hiểm, thuế nhập khẩu, VAT, phí Local Charges, phí dịch vụ hải quan và tính giá bán mục tiêu.",
  "category": "Xuất Nhập Khẩu, Hải quan & Logistics",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Trị giá hàng hóa & Incoterms",
      "detail": "Giá FOB/EXW/CIF theo từng mã hàng (SKU), số lượng, đơn vị tính, tỷ giá quy đổi."
    },
    {
      "field": "Cước quốc tế & Bảo hiểm",
      "detail": "Cước biển/hàng không (nếu mua EXW/FOB/FCA) và phí bảo hiểm hàng hóa."
    },
    {
      "field": "Thuế suất áp dụng",
      "detail": "Thuế suất NK (theo C/O hoặc MFN), Thuế TTĐB, Thuế BVMT, Thuế tự vệ/chống bán phá giá (nếu có) và Thuế VAT."
    },
    {
      "field": "Chi phí cảng & Logistics nội địa",
      "detail": "Local Charges đầu xuất (nếu EXW), Local Charges đầu nhập (THC, D/O, CIC, Vệ sinh cont), phí mở tờ khai, kiểm tra chuyên ngành, phí nâng hạ và trucking về kho."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Chuẩn hóa tỷ giá và quy đổi trị giá hàng về giá CIF",
      "actions": [
        "Xác định tỷ giá thanh toán thực tế (mua ngoại tệ tại ngân hàng) và tỷ giá tính thuế hải quan (công bố thứ 5 hàng tuần).",
        "Quy đổi trị giá hàng về giá CIF tại cảng đến (nếu mua EXW/FOB, cộng thêm cước quốc tế và bảo hiểm)."
      ]
    },
    {
      "stepTitle": "Tính toán chính xác các sắc thuế tại khâu nhập khẩu",
      "actions": [
        "Tính Thuế NK = Trị giá tính thuế (theo tỷ giá hải quan) x Thuế suất NK.",
        "Tính Thuế TTĐB, Thuế BVMT (nếu có) và Thuế VAT hàng nhập khẩu (tách riêng VAT vì doanh nghiệp khấu trừ VAT sẽ không tính VAT vào giá vốn)."
      ]
    },
    {
      "stepTitle": "Tổng hợp toàn bộ chi phí Logistics, Hải quan và Tài chính",
      "actions": [
        "Cộng dồn phí Local Charges đầu nhập, phí nâng hạ cảng, phí hải quan, phí kiểm tra chuyên ngành, phí trucking từ cảng về kho.",
        "Tính thêm phí chuyển tiền quốc tế / phí mở L/C và chi phí vốn (lãi vay nếu có) để phản ánh đúng chi phí thực tế."
      ]
    },
    {
      "stepTitle": "Phân bổ chi phí chung về từng đơn vị sản phẩm (Unit Landed Cost)",
      "actions": [
        "Chọn tiêu thức phân bổ hợp lý cho container ghép nhiều mã hàng: phân bổ cước/Local Charges theo CBM hoặc Trọng lượng; phân bổ thuế/bảo hiểm theo Trị giá hàng.",
        "Tính ra Đơn giá vốn về kho cho từng SKU."
      ]
    },
    {
      "stepTitle": "Xây dựng giá bán mục tiêu và phân tích độ nhạy",
      "actions": [
        "Tính giá bán tối thiểu dựa trên biên lợi nhuận gộp mục tiêu (Gross Margin) hoặc tỷ lệ Markup.",
        "Chạy kịch bản độ nhạy khi tỷ giá tăng 2-3% hoặc cước biển biến động."
      ]
    }
  ],
  "rules": [
    "Total Landed Cost (DN khấu trừ VAT) = Trị giá hàng (theo tỷ giá thanh toán) + Cước & Bảo hiểm + Thuế NK + Thuế TTĐB/BVMT + Local Charges + Phí HQ & Kiểm tra chuyên ngành + Trucking về kho + Phí ngân hàng.",
    "Thuế VAT hàng nhập khẩu được khấu trừ KHÔNG tính vào giá vốn (chỉ tính vào dòng tiền cần chuẩn bị khi thông quan).",
    "Giá bán (chưa VAT) = Unit Landed Cost / (1 - Tỷ lệ lợi nhuận gộp mục tiêu)."
  ],
  "pitfalls": [
    "Lấy giá FOB nhân hệ số ước lượng cảm tính (ví dụ nhân 1.15) mà bỏ quên phí Local Charges, kiểm tra chuyên ngành hoặc thuế chống bán phá giá, dẫn đến lỗ ngay khi bán.",
    "Tính nhầm cả VAT được khấu trừ vào giá vốn (gây đội giá bán mất cạnh tranh) hoặc ngược lại quên chuẩn bị tiền mặt nộp VAT tại cảng (gây đứt dòng tiền).",
    "Phân bổ cước vận tải hàng cồng kềnh (nhẹ nhưng tốn thể tích) theo trị giá thay vì theo CBM, làm sai lệch giá vốn giữa các mã hàng."
  ],
  "checklist": [
    "Bảng tính Excel/cấu trúc Landed Cost chi tiết theo từng dòng chi phí và từng mã SKU.",
    "Tách bạch rõ dòng tiền cần nộp tại cảng (gồm VAT) và giá vốn kế toán (không gồm VAT khấu trừ).",
    "Bảng đề xuất giá bán theo các mức biên lợi nhuận mục tiêu.",
    "Phân tích độ nhạy biến động tỷ giá và cước vận chuyển."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
