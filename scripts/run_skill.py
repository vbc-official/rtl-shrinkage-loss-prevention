#!/usr/bin/env python3
"""Python runner and input validator for rtl-shrinkage-loss-prevention."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "218",
  "slug": "rtl-shrinkage-loss-prevention",
  "title": "Kiểm soát thất thoát, hao hụt hàng hóa tại kho và điểm bán",
  "description": "Xây dựng hệ thống phòng chống thất thoát (Loss Prevention) toàn diện tại kho hàng và cửa hàng bán lẻ nhằm kiểm soát tỷ lệ hao hụt (Shrinkage) từ gian lận nội bộ, trộm cắp bên ngoài, sai sót hành chính và hư hỏng.",
  "category": "Bán lẻ, POS, Kho vận & Chuỗi cung ứng",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Báo cáo chênh lệch kiểm kê",
      "detail": "Dữ liệu kiểm kê 3-6 tháng gần nhất phân tích theo từng cửa hàng/kho và từng nhóm SKU bị mất nhiều nhất."
    },
    {
      "field": "Dữ liệu ngoại lệ POS (POS Exceptions)",
      "detail": "Danh sách các giao dịch hủy hóa đơn (Void), giảm giá bằng tay, hoàn tiền (Refund), mở két tiền không có giao dịch (No Sale)."
    },
    {
      "field": "Hệ thống an ninh hiện có",
      "detail": "Bản đồ góc quay Camera CCTV, cổng từ an ninh (EAS), tem từ cứng/mềm và quy trình bảo vệ."
    },
    {
      "field": "Định mức hao hụt ngành",
      "detail": "Ngưỡng tỷ lệ thất thoát cho phép của doanh nghiệp (ví dụ 0.3% cho điện máy/thời trang, 0.8%-1.5% cho thực phẩm tươi sống)."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Đo lường tỷ lệ thất thoát và khoanh vùng điểm nóng",
      "actions": [
        "Tính toán tỷ lệ Shrinkage (%) cho từng kho và từng cửa hàng để xếp hạng các điểm có rủi ro cao nhất.",
        "Lập danh sách Top 20 SKU thường xuyên bị thiếu hụt (High-shrink SKUs) để áp dụng biện pháp bảo vệ đặc biệt."
      ]
    },
    {
      "stepTitle": "Kiểm soát sai sót hành chính và gian lận nhà cung cấp",
      "actions": [
        "Kiểm tra quy trình nhập hàng tại cửa hàng/kho: bắt buộc đếm 100% hàng nhập, không ký nhận khống theo phiếu giao hàng của tài xế NCC.",
        "Rà soát các mã hay bị quét nhầm biến thể (ví dụ quét 1 sản phẩm giá rẻ 2 lần thay vì quét 2 sản phẩm khác màu/khác giá) và lỗi quy đổi đơn vị tính."
      ]
    },
    {
      "stepTitle": "Kiểm toán các giao dịch ngoại lệ tại quầy POS (POS Exception Audit)",
      "actions": [
        "Thiết lập phân quyền trên POS: Thu ngân không được tự ý xóa dòng hàng, hủy bill, giảm giá tay hoặc hoàn tiền mà phải có mã PIN/thẻ của Cửa hàng trưởng.",
        "Kiểm tra chéo camera tại quầy thu ngân đối với các giao dịch hủy bill, trả hàng hoặc mở ngăn kéo tiền bất thường."
      ]
    },
    {
      "stepTitle": "Gia cố an ninh vật lý tại điểm bán và kho hàng",
      "actions": [
        "Gắn tem từ (EAS) hoặc đặt trong tủ kính có khóa đối với các SKU giá trị cao, kích thước nhỏ; xóa góc chết camera ở khu vực thay đồ, góc khuất kệ hàng và cửa sau.",
        "Áp dụng quy định kiểm tra túi xách/tư trang nhân viên khi ra về và khóa cửa xuất rác/nhận hàng khi không có giám sát."
      ]
    },
    {
      "stepTitle": "Xây dựng cơ chế thưởng phạt và văn hóa minh bạch",
      "actions": [
        "Ban hành Nội quy lao động quy định rõ trách nhiệm vật chất và định mức hao hụt được phép; gắn KPI giữ tỷ lệ thất thoát dưới ngưỡng vào thưởng hiệu suất của Cửa hàng trưởng/Thủ kho.",
        "Thực hiện kiểm kê đột xuất (Spot Check) các nhóm hàng nhạy cảm hàng tuần để tạo tính răn đe."
      ]
    }
  ],
  "rules": [
    "Tỷ lệ thất thoát (Shrinkage Rate %) = ((Giá trị tồn kho sổ sách - Giá trị tồn kho thực tế sau kiểm kê) / Tổng doanh thu thuần trong kỳ) * 100%.",
    "Quy tắc Kiểm soát Quầy thu ngân (POS Rule): Cấm tuyệt đối nhân viên tự thanh toán cho chính mình hoặc người thân; mọi giao dịch hoàn tiền mặt (Refund) bắt buộc có chữ ký xác nhận của khách hàng (SĐT) và Quản lý.",
    "Quy tắc 3 Không tại Kho/Cửa hàng: Không có người lạ vào khu vực kho; Không tự ý mang hàng ra ngoài không có phiếu xuất; Không để hàng hóa chung khu vực đồ cá nhân nhân viên."
  ],
  "pitfalls": [
    "Mặc định đổ hết lỗi mất hàng cho 'khách ăn trộm' trong khi thực tế hơn 50% thất thoát đến từ sai sót nhập liệu, nhầm mã vạch hoặc gian lận nội bộ tại quầy POS.",
    "Lắp camera nhưng góc quay bị che bởi kệ hàng, không soi rõ bàn tay thu ngân và màn hình POS hoặc ổ cứng lưu trữ dưới 7 ngày không đủ tra cứu khi kiểm kê.",
    "Cài đặt quyền admin/quản lý cho toàn bộ nhân viên thu ngân dẫn đến nhân viên tự hủy đơn sau khi đã thu tiền mặt của khách."
  ],
  "checklist": [
    "Báo cáo phân tích tỷ lệ Shrinkage theo cửa hàng/kho và Top SKU thất thoát cao.",
    "Ma trận phân quyền POS và danh sách các giao dịch ngoại lệ (Void/Refund/Discount) cần kiểm toán hàng tuần.",
    "Checklist kiểm tra an ninh vật lý (Camera, Cổng từ, Tem từ, Kiểm soát cửa sau & rác thải).",
    "Quy định nội bộ về định mức hao hụt và cơ chế xử lý/bồi thường chênh lệch kiểm kê."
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
