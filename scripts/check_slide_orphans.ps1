# Tim chu le roi xuong dong (dong cuoi cua doan chi co mot chu) trong file pptx, bang chinh PowerPoint.
# Dung PowerPoint de ngat dong that theo font da cai, khong uoc luong.
# Kiem them chu tran khung: chieu cao chu lon hon chieu cao o.
#
#   powershell -File scripts/check_slide_orphans.ps1 -Deck doc\HoNgocPhuongNhu_NguyenXuanDinh\Slide_Nhom.pptx
#
# Thoat ma 1 neu con loi, 0 neu sach.
param([Parameter(Mandatory = $true)][string]$Deck)

$path = (Resolve-Path $Deck).Path
$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($path, $true, $false, $false)
$problems = New-Object System.Collections.Generic.List[string]

function Test-Range($range, [string]$where, $frameHeight) {
    $count = $range.Paragraphs().Count
    for ($i = 1; $i -le $count; $i++) {
        $para = $range.Paragraphs($i)
        $text = $para.Text.Trim()
        if ($text.Length -eq 0) { continue }
        $lines = $para.Lines().Count
        if ($lines -gt 1) {
            $last = $para.Lines($lines).Text.Trim()
            $words = @($last -split '\s+' | Where-Object { $_ -ne '' })
            if ($words.Count -le 1) {
                $problems.Add("$where | chu le '$last' | $text")
            }
        }
    }
    if ($frameHeight -gt 0 -and $range.BoundHeight -gt $frameHeight + 2) {
        $problems.Add("$where | tran khung $([int]$range.BoundHeight) > $([int]$frameHeight) pt | $($range.Text.Trim())")
    }
}

foreach ($slide in $pres.Slides) {
    foreach ($shape in $slide.Shapes) {
        $where = "slide $($slide.SlideIndex) $($shape.Name)"
        if ($shape.HasTable) {
            $table = $shape.Table
            for ($r = 1; $r -le $table.Rows.Count; $r++) {
                for ($c = 1; $c -le $table.Columns.Count; $c++) {
                    $cell = $table.Cell($r, $c).Shape
                    if ($cell.TextFrame.HasText) { Test-Range $cell.TextFrame.TextRange "$where o($r,$c)" 0 }
                }
            }
        } elseif ($shape.HasTextFrame -and $shape.TextFrame.HasText) {
            Test-Range $shape.TextFrame.TextRange $where $shape.Height
        }
    }
}
$pres.Close(); $app.Quit()

if ($problems.Count -eq 0) { Write-Output "ORPHAN CHECK OK"; exit 0 }
$problems | ForEach-Object { Write-Output $_ }
Write-Output "Con $($problems.Count) loi"
exit 1
