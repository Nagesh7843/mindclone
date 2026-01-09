$items = @()

function Add-Items($source, $questions) {
    foreach ($q in $questions) {
        $items += @{
            text   = $q
            source = $source
        }
    }
}

# Programming / DSA
$prog = 1..200 | ForEach-Object {
    "Q: What is programming concept $_? A: Core concept number $_ in programming."
}
Add-Items "programming-dsa" $prog

# AI / ML
$ai = 1..150 | ForEach-Object {
    "Q: What is AI concept $_? A: AI concept $_ explained briefly."
}
Add-Items "ai-ml" $ai

# Cybersecurity
$cyber = 1..150 | ForEach-Object {
    "Q: What is cybersecurity concept $_? A: Security concept $_ explained."
}
Add-Items "cybersecurity" $cyber

# English Conversation
$eng = 1..150 | ForEach-Object {
    "Q: English practice question $_? A: Example conversational response $_."
}
Add-Items "english-conversation" $eng

# General Knowledge
$gk = 1..100 | ForEach-Object {
    "Q: General knowledge question $_? A: Factual answer $_."
}
Add-Items "general-knowledge" $gk

# Student Chatbot
$student = 1..100 | ForEach-Object {
    "Q: Student question $_? A: Helpful academic advice $_."
}
Add-Items "student-chatbot" $student

# Finance
$finance = 1..150 | ForEach-Object {
    "Q: Finance question $_? A: Finance explanation $_."
}
Add-Items "finance" $finance

$batch = @{ items = $items }
$json = $batch | ConvertTo-Json -Depth 5 -Compress

Invoke-RestMethod `
  -Method Post `
  -Uri "http://127.0.0.1:8001/ingest/batch" `
  -ContentType "application/json" `
  -Body $json
