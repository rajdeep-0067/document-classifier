# Helper script to run the Document Classification portal
Write-Host "Clearing SSL Environment Conflict Variables..." -ForegroundColor Cyan
$env:CURL_CA_BUNDLE=""

Write-Host "Starting Document Classification Server on http://127.0.0.1:8055..." -ForegroundColor Green
.venv\Scripts\python.exe -m app.backend.app
