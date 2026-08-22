$path = 'frontend\src\app\workspace\[id]\pipeline\page.tsx'
$content = Get-Content -LiteralPath $path -Raw

$content = $content -replace '(?s)setEventLog\(\[\s*\{\s*message: `AnalysisJob \$\{job.id\} created and queued\.`,\s*timestamp: new Date\(\)\.toISOString\(\),\s*\},?\s*\]\)', 'setEventLog([{ job_id: job.id, status: job.status, current_stage: job.current_stage, progress_pct: job.progress_pct, message: `AnalysisJob ${job.id} created and queued.`, timestamp: new Date().toISOString() } as SSEJobEvent])'

Set-Content -LiteralPath $path -Value $content
