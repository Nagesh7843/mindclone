Param(
    [string]$BaseUrl = "http://127.0.0.1:8001"
)

Write-Host "== MindClone Smoke Test ==" -ForegroundColor Cyan
Write-Host "Base URL: $BaseUrl" -ForegroundColor Cyan

function Invoke-JsonPost {
    param(
        [string]$Path,
        [hashtable]$Body
    )
    try {
        $json = $Body | ConvertTo-Json
        $resp = Invoke-RestMethod -Uri "$BaseUrl$Path" -Method POST -Body $json -ContentType "application/json"
        return $resp
    } catch {
        Write-Host "POST $Path failed: $($_.Exception.Message)" -ForegroundColor Red
        return $null
    }
}

function Invoke-JsonGet {
    param([string]$Path)
    try {
        $resp = Invoke-RestMethod -Uri "$BaseUrl$Path" -Method GET
        return $resp
    } catch {
        Write-Host "GET $Path failed: $($_.Exception.Message)" -ForegroundColor Red
        return $null
    }
}

# Health
Write-Host "\n[1/4] GET /health" -ForegroundColor Yellow
$health = Invoke-JsonGet "/health"
$health | ConvertTo-Json -Depth 5

# Embeddings
Write-Host "\n[2/4] POST /embeddings/" -ForegroundColor Yellow
$embResp = Invoke-JsonPost "/embeddings/" @{ text = "hello world" }
$embResp | ConvertTo-Json -Depth 5

# Ingest
Write-Host "\n[3/4] POST /ingest/" -ForegroundColor Yellow
$ingResp = Invoke-JsonPost "/ingest/" @{ text = "This is a small sample of ingested text."; source = "api" }
$ingResp | ConvertTo-Json -Depth 5

# Query
Write-Host "\n[4/4] POST /query/" -ForegroundColor Yellow
$qResp = Invoke-JsonPost "/query/" @{ question = "What did we ingest?" }
$qResp | ConvertTo-Json -Depth 5

Write-Host "\n== Smoke Test Complete ==" -ForegroundColor Cyan
