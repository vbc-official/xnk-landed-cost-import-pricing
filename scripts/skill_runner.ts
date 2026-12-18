import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
