$docxPath = (Resolve-Path "IITP_CET_AI_Final_Capstone_Report.docx").Path
$pdfPath = [System.IO.Path]::Combine((Get-Location).Path, "IITP_CET_AI_Final_Capstone_Report.pdf")

Write-Host "Opening Word application..."
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open($docxPath)
    Write-Host "Exporting to PDF: $pdfPath"
    # wdExportFormatPDF = 17
    $doc.ExportAsFixedFormat($pdfPath, 17)
    $doc.Close([ref]0)
    Write-Host "PDF export finished successfully."
}
catch {
    Write-Host "Error occurred during conversion: $($_.Exception.Message)"
}
finally {
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}
