param([Parameter(Mandatory=$true)][string]$DocumentName)
$ErrorActionPreference='Stop'
$reportRoot='D:\PROJECT\BIRD_CBIR_CLEAN\reports\chuong_3_4_tieu_luan_20261203'
$documentPath=[IO.Path]::GetFullPath((Join-Path $reportRoot $DocumentName))
if (-not $documentPath.StartsWith($reportRoot+'\',[StringComparison]::OrdinalIgnoreCase)) { throw 'Report-only target required' }
$pdfPath=[IO.Path]::ChangeExtension($documentPath,'.pdf')
$logPath=[IO.Path]::ChangeExtension($documentPath,'.word-log.txt')
function Log-Stage([string]$message) { Add-Content -LiteralPath $logPath -Encoding utf8 -Value ((Get-Date -Format o)+' '+$message) }
Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public static class ReportWindowProcess { [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint process); }'
$existingWordIds=@(Get-Process -Name WINWORD -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id)
$wordApp=$null;$wordDoc=$null;$ownedInstance=$false
try {
    Log-Stage 'Creating a separate Word COM instance'
    $wordApp=New-Object -ComObject Word.Application
    [uint32]$reportWordId=0
    # Word.Application has no application-level Hwnd (unlike Excel).
    # Match the newly created process, without attaching to the user's instance.
    $newWordProcesses=@(Get-Process -Name WINWORD -ErrorAction SilentlyContinue | Where-Object { $existingWordIds -notcontains $_.Id })
    if ($newWordProcesses.Count -eq 1) { $reportWordId=[uint32]$newWordProcesses[0].Id }
    Log-Stage ('Word PID='+$reportWordId)
    if ($reportWordId -eq 0 -or $existingWordIds -contains [int]$reportWordId) { throw 'Will not modify or close an existing user Word instance' }
    $ownedInstance=$true
    $wordApp.Visible=$false
    $wordApp.DisplayAlerts=0
    Log-Stage 'Opening report read-only'
    $wordDoc=$wordApp.Documents.Open($documentPath,$false,$true,$false)
    Log-Stage 'Opened; repaginating'
    $wordDoc.Repaginate()
    Log-Stage 'Exporting PDF'
    $wordDoc.ExportAsFixedFormat($pdfPath,17)
    $summary=[ordered]@{docx=$documentPath;pdf=$pdfPath;pages=$wordDoc.ComputeStatistics(2);equations=$wordDoc.OMaths.Count;tables=$wordDoc.Tables.Count;read_only=$true;owned_word_pid=$reportWordId;existing_user_word_ids=$existingWordIds}
    $summary | ConvertTo-Json | Set-Content -LiteralPath ([IO.Path]::ChangeExtension($documentPath,'.word-layout.json')) -Encoding utf8
    Log-Stage 'PDF complete'
    $summary | ConvertTo-Json
}
finally {
    if ($ownedInstance) {
        if ($null -ne $wordDoc) { $wordDoc.Close(0) }
        if ($null -ne $wordApp) { $wordApp.Quit() }
    }
}
