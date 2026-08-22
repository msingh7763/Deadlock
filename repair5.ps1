$path = 'frontend\src\app\workspace\[id]\pipeline\page.tsx'
$content = Get-Content -LiteralPath $path -Raw

$content = $content -replace 'import \{ use, useEffect, useState, useCallback \} from "react";', 'import { use, useEffect, useState, useCallback, useRef } from "react";'
$content = $content -replace 'const \[startingJob, setStartingJob\] = useState\(false\);', "const [startingJob, setStartingJob] = useState(false);`n  const logEndRef = useRef<HTMLDivElement>(null);"

Set-Content -LiteralPath $path -Value $content
