# EVGG Project - PowerShell Test Commands
# Run these commands to test the API

# ============================================================================
# HEALTH CHECK
# ============================================================================

# Simple health check
Invoke-WebRequest http://127.0.0.1:8000/health -UseBasicParsing | Select-Object -ExpandProperty Content

# ============================================================================
# POLICY EVALUATION
# ============================================================================

# Test policy evaluation endpoint
$policyBody = @{
    policy_id = "cs101_spring2026"
    context = @{
        student_id = "s123456"
        course_id = "cs101"
        assessment_type = "essay"
        role = "student"
        submission_time = "2026-01-26T02:50:00Z"
        accessibility_accommodation = @()
    }
    action = "submit_assignment"
} | ConvertTo-Json

Invoke-WebRequest http://127.0.0.1:8000/api/v1/policy/evaluate `
  -Method POST `
  -Headers @{"Content-Type"="application/json"} `
  -Body $policyBody `
  -UseBasicParsing | Select-Object -ExpandProperty Content

# ============================================================================
# AUDIT LOGGING
# ============================================================================

# Test AI use logging
$auditBody = @{
    student_id = "s123456"
    course_id = "cs101"
    assessment_id = "assignment_1"
    ai_used = $true
    ai_tool_category = "code_generation"
    disclosure = "Used GitHub Copilot for skeleton code"
} | ConvertTo-Json

Invoke-WebRequest http://127.0.0.1:8000/api/v1/audit/log `
  -Method POST `
  -Headers @{"Content-Type"="application/json"} `
  -Body $auditBody `
  -UseBasicParsing | Select-Object -ExpandProperty Content

# ============================================================================
# OPEN DASHBOARD IN BROWSER
# ============================================================================

# Open the web dashboard
Start-Process http://localhost:3000

# Open Swagger UI
Start-Process http://127.0.0.1:8000/docs

# ============================================================================
# BATCH TEST SCRIPT
# ============================================================================

Write-Host "=== EVGG API Test Suite ===" -ForegroundColor Cyan
Write-Host ""

# Test 1: Health
Write-Host "Test 1: Health Check" -ForegroundColor Green
try {
    $health = Invoke-WebRequest http://127.0.0.1:8000/health -UseBasicParsing
    if ($health.StatusCode -eq 200) {
        Write-Host "✅ Backend is healthy" -ForegroundColor Green
        Write-Host $health.Content
    }
} catch {
    Write-Host "❌ Health check failed: $_" -ForegroundColor Red
}

Write-Host ""

# Test 2: API Root
Write-Host "Test 2: API Root" -ForegroundColor Green
try {
    $root = Invoke-WebRequest http://127.0.0.1:8000/ -UseBasicParsing
    if ($root.StatusCode -eq 200) {
        Write-Host "✅ API root accessible" -ForegroundColor Green
        Write-Host $root.Content
    }
} catch {
    Write-Host "❌ API root failed: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "=== Tests Complete ===" -ForegroundColor Cyan

# ============================================================================
# DOCUMENTATION LINKS
# ============================================================================

# Open documentation
# Start-Process "file:///D:\Information Technology in Education\evgg\README_START_HERE.md"
# Start-Process "file:///D:\Information Technology in Education\evgg\COMPLETION_REPORT.md"

# ============================================================================
# STOP SERVICES
# ============================================================================

# To stop the services, use Ctrl+C in the respective terminal windows
# Or run these commands to kill the processes:

# Get-Process python | Where-Object {$_.CommandLine -match "uvicorn"} | Stop-Process
# Get-Process python | Where-Object {$_.CommandLine -match "simple_server"} | Stop-Process

# ============================================================================
