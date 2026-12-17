$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$reportDirectory = Join-Path $projectRoot 'docs\etappe-9\lighthouse'
New-Item -ItemType Directory -Force -Path $reportDirectory | Out-Null
$server = Start-Process python -ArgumentList '-m','http.server','4191','--directory','hosting' -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru
$env:CHROME_PATH = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$targets = [ordered]@{
  'home-de' = 'http://127.0.0.1:4191/'
  'home-en' = 'http://127.0.0.1:4191/en/'
  'tools-de' = 'http://127.0.0.1:4191/tools/'
  'tools-en' = 'http://127.0.0.1:4191/en/tools/'
  'planner-de' = 'http://127.0.0.1:4191/schichtplaner-online.html'
  'planner-en' = 'http://127.0.0.1:4191/en/schichtplaner-online.html'
}
try {
  Start-Sleep -Milliseconds 750
  foreach ($entry in $targets.GetEnumerator()) {
    $output = Join-Path $reportDirectory ($entry.Key + '.json')
    npx --yes lighthouse $entry.Value --quiet --chrome-flags='--headless=new --disable-gpu' --only-categories=performance,accessibility,best-practices,seo --output=json --output-path=$output
    if ($LASTEXITCODE -ne 0) { throw "Lighthouse failed for $($entry.Key)" }
  }
} finally {
  Stop-Process -Id $server.Id -Force -ErrorAction SilentlyContinue
}
$summary = foreach ($entry in $targets.GetEnumerator()) {
  $report = Get-Content (Join-Path $reportDirectory ($entry.Key + '.json')) -Raw | ConvertFrom-Json
  [pscustomobject]@{
    page = $entry.Key
    performance = [math]::Round($report.categories.performance.score * 100)
    accessibility = [math]::Round($report.categories.accessibility.score * 100)
    bestPractices = [math]::Round($report.categories.'best-practices'.score * 100)
    seo = [math]::Round($report.categories.seo.score * 100)
    lcpMs = [math]::Round($report.audits.'largest-contentful-paint'.numericValue)
    cls = [math]::Round($report.audits.'cumulative-layout-shift'.numericValue, 3)
    tbtMs = [math]::Round($report.audits.'total-blocking-time'.numericValue)
  }
}
$summary | ConvertTo-Json | Set-Content (Join-Path $reportDirectory 'summary.json') -Encoding utf8
$summary | Format-Table -AutoSize
