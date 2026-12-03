$ErrorActionPreference = 'Stop'
$reportRoot = 'D:\PROJECT\BIRD_CBIR_CLEAN\reports\chuong_3_4_20261203'
$reportFile = Join-Path $reportRoot 'BAO_CAO_CHUONG_3_4.docx'
$pdfFile = Join-Path $reportRoot 'BAO_CAO_CHUONG_3_4.pdf'
$wordInstance = $null
$reportDocument = $null
try {
    $wordInstance = New-Object -ComObject Word.Application
    $wordInstance.Visible = $false
    $wordInstance.DisplayAlerts = 0
    # ReadOnly=true. Never open or save the original user-provided report.
    $reportDocument = $wordInstance.Documents.Open($reportFile, $false, $true)
    $reportDocument.Repaginate()
    $reportDocument.ExportAsFixedFormat($pdfFile,17)
    $layout = [ordered]@{
        pages = $reportDocument.ComputeStatistics(2)
        words = $reportDocument.ComputeStatistics(0)
        omath_count_in_word = $reportDocument.OMaths.Count
        tables_in_word = $reportDocument.Tables.Count
        report_opened_read_only = $true
        original_user_word_opened = $false
        docx_saved_by_word = $false
        pdf = $pdfFile
    }
    $layout | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $reportRoot 'evidence\word_layout.json') -Encoding utf8
    $layout | ConvertTo-Json
}
finally {
    if ($null -ne $reportDocument) { $reportDocument.Close(0) }
    if ($null -ne $wordInstance) { $wordInstance.Quit() }
}
