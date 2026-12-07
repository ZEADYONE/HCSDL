param([string]$OutputBase='BAO_CAO_CHUONG_3_4_KHAC_PHUC',[string]$CheckDir='_kiem_tra_sau_sua')
$ErrorActionPreference='Stop'
$reportRoot='D:\PROJECT\BIRD_CBIR_CLEAN\reports\chuong_3_4_khac_phuc_20261203'
$documentPath=Join-Path $reportRoot ($OutputBase+'.docx')
$pdfPath=[IO.Path]::ChangeExtension($documentPath,'.pdf')
$logPath=[IO.Path]::ChangeExtension($documentPath,'.word-log.txt')
function Log-Stage([string]$message) { Add-Content -LiteralPath $logPath -Encoding utf8 -Value ((Get-Date -Format o)+' '+$message) }
$existingWordIds=@(Get-Process -Name WINWORD -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id)
$wordApp=$null;$wordDoc=$null;$ownedInstance=$false
try {
    $wordApp=New-Object -ComObject Word.Application
    $fresh=@(Get-Process -Name WINWORD -ErrorAction SilentlyContinue | Where-Object { $existingWordIds -notcontains $_.Id })
    if ($fresh.Count -ne 1) { throw 'Cannot identify private Word process; existing user instances will not be touched' }
    $ownedInstance=$true;$ownedWordId=$fresh[0].Id
    $wordApp.Visible=$false;$wordApp.DisplayAlerts=0
    Log-Stage ('Opening only newly generated FINAL document, owned PID '+$ownedWordId)
    $wordDoc=$wordApp.Documents.Open($documentPath,$false,$false,$false)
    if ($wordDoc.ReadOnly) { throw 'FINAL document is locked; do not overwrite another open document' }
    $pageHistory=@()
    for ($pass=0;$pass -lt 3;$pass++) {
        $wordDoc.Repaginate()
        $null=$wordDoc.Fields.Update()
        for ($i=1;$i -le $wordDoc.TablesOfContents.Count;$i++) {
            $toc=$wordDoc.TablesOfContents.Item($i)
            $toc.Update()
            $toc.Range.Font.Name='Times New Roman';$toc.Range.Font.Size=13;$toc.Range.Font.Color=0
            $toc.Range.Font.Bold=0
            $toc.Range.ParagraphFormat.SpaceBefore=0;$toc.Range.ParagraphFormat.SpaceAfter=1
            $toc.Range.ParagraphFormat.LineSpacingRule=0
            $toc.Range.ParagraphFormat.KeepWithNext=0
        }
        $wordDoc.Repaginate()
        for ($i=1;$i -le $wordDoc.TablesOfContents.Count;$i++) { $wordDoc.TablesOfContents.Item($i).UpdatePageNumbers() }
        $pageHistory+= $wordDoc.ComputeStatistics(2)
        Log-Stage ('Fields updated, pass '+$pass+', pages '+$pageHistory[-1])
    }
    $indexes=@()
    for ($i=1;$i -le $wordDoc.TablesOfContents.Count;$i++) {
        $range=$wordDoc.TablesOfContents.Item($i).Range
        $indexes+= [ordered]@{index=$i;paragraphs=$range.Paragraphs.Count;text=$range.Text}
    }
    if ($indexes.Count -ne 3) { throw 'Expected populated contents, figure list, and table list' }
    $wordDoc.Save()
    $wordDoc.ExportAsFixedFormat($pdfPath,17)
    $summary=[ordered]@{docx=$documentPath;pdf=$pdfPath;pages=$wordDoc.ComputeStatistics(2);equations=$wordDoc.OMaths.Count;tables=$wordDoc.Tables.Count;indexes=$indexes;page_history=$pageHistory;owned_word_pid=$ownedWordId;existing_user_word_ids=$existingWordIds}
    $checksPath=Join-Path $reportRoot $CheckDir
    if (-not (Test-Path -LiteralPath $checksPath)) { New-Item -ItemType Directory -Path $checksPath | Out-Null }
    $summary | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $checksPath 'word_layout.json') -Encoding utf8
    Log-Stage 'Saved populated indexes and exported PDF'
    [ordered]@{pages=$summary.pages;equations=$summary.equations;tables=$summary.tables;index_count=$indexes.Count;page_history=$pageHistory} | ConvertTo-Json
}
finally {
    if ($ownedInstance) {
        if ($null -ne $wordDoc) { $wordDoc.Close(0) }
        if ($null -ne $wordApp) { $wordApp.Quit() }
    }
}
