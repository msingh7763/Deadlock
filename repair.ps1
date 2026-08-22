$path = 'frontend\src\app\workspace\[id]\pipeline\page.tsx'
$content = Get-Content -LiteralPath $path -Raw

# Replace the mangled Live SSE Event Log section
$newSection = @"
              {/* Live SSE Event Log */}
              <div>
                <h4 className="text-xs font-semibold text-gray-300 uppercase tracking-wider mb-2 flex items-center justify-between">
                  <span>Live SSE Event Stream</span>
                  <span className="text-[10px] text-gray-500 font-mono">
                    {eventLog.length} events received
                  </span>
                </h4>
                <div className="bg-gray-900 rounded-lg p-4 font-mono text-xs overflow-y-auto max-h-[300px] border border-gray-800 shadow-inner">
                  {eventLog.length === 0 ? (
                    <div className="text-gray-500 italic">Waiting for pipeline events...</div>
                  ) : (
                    eventLog.map((evt, idx) => (
                      <div key={idx} className="mb-1 text-gray-300">
                        <span className="text-indigo-400">[{new Date(evt.timestamp).toLocaleTimeString()}]</span>{" "}
                        <span className="text-gray-400 mr-2">{evt.current_stage}:</span>
                        {evt.message}
                      </div>
                    ))
                  )}
                  <div ref={logEndRef} />
                </div>
              </div>

              {/* Show Extraction Results if extraction is complete or partial failure */}
              {(activeJob.status === "COMPLETED" || activeJob.status === "PARTIAL_FAILURE") && (
                <ExtractionResults workspaceId={workspaceId} sources={sources} />
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
"@

$content = $content -replace '(?s)\{\/\* Live SSE Event Log \*\/\}.+', $newSection

Set-Content -LiteralPath $path -Value $content
