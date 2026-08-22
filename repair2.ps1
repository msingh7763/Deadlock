$path = 'frontend\src\app\workspace\[id]\pipeline\page.tsx'
$content = Get-Content -LiteralPath $path -Raw

$content = $content -replace 'useState<\{ message: string; timestamp: string \}\[\]>\(\[\]\)', 'useState<SSEJobEvent[]>([])'
$content = $content -replace 'setEventLog\(\(prev\) => \[\.\.\.prev, \{ message: event.message, timestamp: event.timestamp \}\]\)', 'setEventLog((prev) => [...prev, event])'
$content = $content -replace '(?s)setEventLog\(\[\s+\{\s*message: "Disconnected from live stream\.",\s*timestamp: new Date\(\)\.toISOString\(\),\s*\}\s*\]\)', 'setEventLog((prev) => [...prev, { job_id: activeJob.id, status: activeJob.status, current_stage: activeJob.current_stage, progress_pct: activeJob.progress_pct, message: "Disconnected from live stream.", timestamp: new Date().toISOString() } as SSEJobEvent])'

Set-Content -LiteralPath $path -Value $content
