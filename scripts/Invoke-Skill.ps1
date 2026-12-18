<#
.SYNOPSIS
PowerShell runner for standalone skill repository rtl-shrinkage-loss-prevention.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/rtl-shrinkage-loss-prevention'
)

$ErrorActionPreference = 'Stop'
$SkillId = '218'
$SkillSlug = 'rtl-shrinkage-loss-prevention'
$RepoUrl = 'https://github.com/vbc-official/rtl-shrinkage-loss-prevention.git'

$RequiredInputs = @(
    @{ Field = 'Báo cáo chênh lệch kiểm kê'; Detail = 'Dữ liệu kiểm kê 3-6 tháng gần nhất phân tích theo từng cửa hàng/kho và từng nhóm SKU bị mất nhiều nhất.' },
    @{ Field = 'Dữ liệu ngoại lệ POS (POS Exceptions)'; Detail = 'Danh sách các giao dịch hủy hóa đơn (Void), giảm giá bằng tay, hoàn tiền (Refund), mở két tiền không có giao dịch (No Sale).' },
    @{ Field = 'Hệ thống an ninh hiện có'; Detail = 'Bản đồ góc quay Camera CCTV, cổng từ an ninh (EAS), tem từ cứng/mềm và quy trình bảo vệ.' },
    @{ Field = 'Định mức hao hụt ngành'; Detail = 'Ngưỡng tỷ lệ thất thoát cho phép của doanh nghiệp (ví dụ 0.3% cho điện máy/thời trang, 0.8%-1.5% cho thực phẩm tươi sống).' }
)
$Checklist = @(
    'Báo cáo phân tích tỷ lệ Shrinkage theo cửa hàng/kho và Top SKU thất thoát cao.',
    'Ma trận phân quyền POS và danh sách các giao dịch ngoại lệ (Void/Refund/Discount) cần kiểm toán hàng tuần.',
    'Checklist kiểm tra an ninh vật lý (Camera, Cổng từ, Tem từ, Kiểm soát cửa sau & rác thải).',
    'Quy định nội bộ về định mức hao hụt và cơ chế xử lý/bồi thường chênh lệch kiểm kê.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Kiểm soát thất thoát, hao hụt hàng hóa tại kho và điểm bán'
            Category = 'Bán lẻ, POS, Kho vận & Chuỗi cung ứng'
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
