param([string]$DocumentName='BAO_CAO_CHUONG_3_4_TIEU_LUAN_HOAN_THIEN.docx')
$ErrorActionPreference='Stop'
$reportRoot='D:\PROJECT\BIRD_CBIR_CLEAN\reports\chuong_3_4_tieu_luan_hoan_thien_20261203'
$documentPath=[IO.Path]::GetFullPath((Join-Path $reportRoot $DocumentName))
if (-not $documentPath.StartsWith($reportRoot+'\',[StringComparison]::OrdinalIgnoreCase)) { throw 'Only revised-report targets are accepted' }
$pdfPath=[IO.Path]::ChangeExtension($documentPath,'.pdf')
$logPath=[IO.Path]::ChangeExtension($documentPath,'.word-log.txt')
function Log-Stage([string]$message) { Add-Content -LiteralPath $logPath -Encoding utf8 -Value ((Get-Date -Format o)+' '+$message) }
$existingWordIds=@(Get-Process -Name WINWORD -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id)
$wordApp=$null;$wordDoc=$null;$ownedInstance=$false
try {
    Log-Stage 'Creating a separate Word COM instance'
    $wordApp=New-Object -ComObject Word.Application
    $fresh=@(Get-Process -Name WINWORD -ErrorAction SilentlyContinue | Where-Object { $existingWordIds -notcontains $_.Id })
    if ($fresh.Count -ne 1) { throw 'Cannot identify a private Word process; leaving existing user instances untouched' }
    $ownedInstance=$true;$ownedWordId=$fresh[0].Id
    $wordApp.Visible=$false;$wordApp.DisplayAlerts=0
    Log-Stage ('Opening revised report read-only in owned PID '+$ownedWordId)
    $wordDoc=$wordApp.Documents.Open($documentPath,$false,$true,$false)
    $wordDoc.Repaginate();Log-Stage 'Exporting PDF'
    $wordDoc.ExportAsFixedFormat($pdfPath,17)
    $summary=[ordered]@{docx=$documentPath;pdf=$pdfPath;pages=$wordDoc.ComputeStatistics(2);equations=$wordDoc.OMaths.Count;tables=$wordDoc.Tables.Count;read_only=$true;owned_word_pid=$ownedWordId;existing_user_word_ids=$existingWordIds}
    $summary | ConvertTo-Json | Set-Content -LiteralPath ([IO.Path]::ChangeExtension($documentPath,'.word-layout.json')) -Encoding utf8
    Log-Stage 'PDF complete';$summary | ConvertTo-Json
}
finally {
    if ($ownedInstance) {
        if ($null -ne $wordDoc) { $wordDoc.Close(0) }
        if ($null -ne $wordApp) { $wordApp.Quit() }
    }
}
