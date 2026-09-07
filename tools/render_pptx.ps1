$root = Join-Path (Get-Location) 'docs\deliverables\pptx-render'
$root = [System.IO.Path]::GetFullPath($root)
if ($root.StartsWith('D:\ENDING_DESIGN\employment-visualization-system\')) {
  if (Test-Path -LiteralPath $root) { Remove-Item -LiteralPath $root -Recurse -Force }
  New-Item -ItemType Directory -Path $root | Out-Null
} else { throw "Unsafe path: $root" }
$pptPath = Join-Path (Get-Location) 'docs\deliverables\高校就业数据可视化分析系统答辩PPT.pptx'
$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($pptPath, $true, $false, $false)
$pres.Export($root, 'PNG', 1600, 900)
$pres.Close()
$app.Quit()
Get-ChildItem -LiteralPath $root -Recurse -File | Select-Object FullName,Length
