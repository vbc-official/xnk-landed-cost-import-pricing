<#
.SYNOPSIS
PowerShell runner for standalone skill repository xnk-landed-cost-import-pricing.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal', 'Playbook')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/xnk-landed-cost-import-pricing'
)

$ErrorActionPreference = 'Stop'
$SkillId = '260'
$SkillSlug = 'xnk-landed-cost-import-pricing'
$RepoUrl = 'https://github.com/vbc-official/xnk-landed-cost-import-pricing.git'

$RequiredInputs = @(
    @{ Field = 'Trị giá hàng hóa & Incoterms'; Detail = 'Giá FOB/EXW/CIF theo từng mã hàng (SKU), số lượng, đơn vị tính, tỷ giá quy đổi.' },
    @{ Field = 'Cước quốc tế & Bảo hiểm'; Detail = 'Cước biển/hàng không (nếu mua EXW/FOB/FCA) và phí bảo hiểm hàng hóa.' },
    @{ Field = 'Thuế suất áp dụng'; Detail = 'Thuế suất NK (theo C/O hoặc MFN), Thuế TTĐB, Thuế BVMT, Thuế tự vệ/chống bán phá giá (nếu có) và Thuế VAT.' },
    @{ Field = 'Chi phí cảng & Logistics nội địa'; Detail = 'Local Charges đầu xuất (nếu EXW), Local Charges đầu nhập (THC, D/O, CIC, Vệ sinh cont), phí mở tờ khai, kiểm tra chuyên ngành, phí nâng hạ và trucking về kho.' }
)
$Checklist = @(
    'Bảng tính Excel/cấu trúc Landed Cost chi tiết theo từng dòng chi phí và từng mã SKU.',
    'Tách bạch rõ dòng tiền cần nộp tại cảng (gồm VAT) và giá vốn kế toán (không gồm VAT khấu trừ).',
    'Bảng đề xuất giá bán theo các mức biên lợi nhuận mục tiêu.',
    'Phân tích độ nhạy biến động tỷ giá và cước vận chuyển.'
)

$WorkflowSteps = @(
    @{ Step = 'Chuẩn hóa tỷ giá và quy đổi trị giá hàng về giá CIF'; Actions = @('Xác định tỷ giá thanh toán thực tế (mua ngoại tệ tại ngân hàng) và tỷ giá tính thuế hải quan (công bố thứ 5 hàng tuần).', 'Quy đổi trị giá hàng về giá CIF tại cảng đến (nếu mua EXW/FOB, cộng thêm cước quốc tế và bảo hiểm).') },
    @{ Step = 'Tính toán chính xác các sắc thuế tại khâu nhập khẩu'; Actions = @('Tính Thuế NK = Trị giá tính thuế (theo tỷ giá hải quan) x Thuế suất NK.', 'Tính Thuế TTĐB, Thuế BVMT (nếu có) và Thuế VAT hàng nhập khẩu (tách riêng VAT vì doanh nghiệp khấu trừ VAT sẽ không tính VAT vào giá vốn).') },
    @{ Step = 'Tổng hợp toàn bộ chi phí Logistics, Hải quan và Tài chính'; Actions = @('Cộng dồn phí Local Charges đầu nhập, phí nâng hạ cảng, phí hải quan, phí kiểm tra chuyên ngành, phí trucking từ cảng về kho.', 'Tính thêm phí chuyển tiền quốc tế / phí mở L/C và chi phí vốn (lãi vay nếu có) để phản ánh đúng chi phí thực tế.') },
    @{ Step = 'Phân bổ chi phí chung về từng đơn vị sản phẩm (Unit Landed Cost)'; Actions = @('Chọn tiêu thức phân bổ hợp lý cho container ghép nhiều mã hàng: phân bổ cước/Local Charges theo CBM hoặc Trọng lượng; phân bổ thuế/bảo hiểm theo Trị giá hàng.', 'Tính ra Đơn giá vốn về kho cho từng SKU.') },
    @{ Step = 'Xây dựng giá bán mục tiêu và phân tích độ nhạy'; Actions = @('Tính giá bán tối thiểu dựa trên biên lợi nhuận gộp mục tiêu (Gross Margin) hoặc tỷ lệ Markup.', 'Chạy kịch bản độ nhạy khi tỷ giá tăng 2-3% hoặc cước biển biến động.') }
)
$Rules = @(
    'Total Landed Cost (DN khấu trừ VAT) = Trị giá hàng (theo tỷ giá thanh toán) + Cước & Bảo hiểm + Thuế NK + Thuế TTĐB/BVMT + Local Charges + Phí HQ & Kiểm tra chuyên ngành + Trucking về kho + Phí ngân hàng.',
    'Thuế VAT hàng nhập khẩu được khấu trừ KHÔNG tính vào giá vốn (chỉ tính vào dòng tiền cần chuẩn bị khi thông quan).',
    'Giá bán (chưa VAT) = Unit Landed Cost / (1 - Tỷ lệ lợi nhuận gộp mục tiêu).'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Tính giá vốn hàng nhập khẩu về kho (Landed Cost) và định giá bán'
            Category = 'Xuất Nhập Khẩu, Hải quan & Logistics'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Playbook' {
        Write-Output "Playbook for $SkillSlug ($SkillId)"
        for ($i = 0; $i -lt $WorkflowSteps.Count; $i++) {
            Write-Output ("{0}. {1}" -f ($i + 1), $WorkflowSteps[$i].Step)
            foreach ($act in $WorkflowSteps[$i].Actions) { Write-Output "   - $act" }
        }
        Write-Output "Rules:"
        foreach ($r in $Rules) { Write-Output "  * $r" }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
