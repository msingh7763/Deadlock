$path = 'frontend\src\app\workspace\[id]\pipeline\page.tsx'
$content = Get-Content -LiteralPath $path -Raw

$content = $content -replace '\{ message: sseData.message, timestamp: sseData.timestamp \}', 'sseData'

Set-Content -LiteralPath $path -Value $content
