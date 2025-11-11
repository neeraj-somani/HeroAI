# ============================================
# HeroAI System Cleanup Script
# ============================================
# This script cleans up all test data for fresh testing
# WARNING: This will permanently delete all test data!

Write-Host "HeroAI System Cleanup" -ForegroundColor Yellow
Write-Host "=========================" -ForegroundColor Yellow
Write-Host ""

# Confirm before proceeding
$confirm = Read-Host "WARNING: This will delete ALL test data. Continue? (yes/no)"
if ($confirm -ne "yes") {
    Write-Host "Cleanup cancelled." -ForegroundColor Red
    exit
}

Write-Host ""
Write-Host "Starting cleanup..." -ForegroundColor Cyan
Write-Host ""

# Step 1: Delete local user data files
Write-Host "Step 1: Deleting local user data files..." -ForegroundColor Cyan
try {
    if (Test-Path "data\users") {
        Remove-Item -Path "data\users" -Recurse -Force -ErrorAction Stop
        Write-Host "   [OK] Deleted: data\users" -ForegroundColor Green
    } else {
        Write-Host "   [INFO] Directory not found: data\users" -ForegroundColor Gray
    }
    
    if (Test-Path "backend\data\users") {
        Remove-Item -Path "backend\data\users" -Recurse -Force -ErrorAction Stop
        Write-Host "   [OK] Deleted: backend\data\users" -ForegroundColor Green
    } else {
        Write-Host "   [INFO] Directory not found: backend\data\users" -ForegroundColor Gray
    }
    
    # Recreate empty directories
    New-Item -ItemType Directory -Path "data\users" -Force | Out-Null
    New-Item -ItemType Directory -Path "backend\data\users" -Force | Out-Null
    Write-Host "   [OK] Recreated empty directories" -ForegroundColor Green
} catch {
    Write-Host "   [ERROR] Error deleting user data: $_" -ForegroundColor Red
}

Write-Host ""

# Step 2: Delete cache files
Write-Host "Step 2: Deleting cache files..." -ForegroundColor Cyan
try {
    if (Test-Path "cache\transcriptions") {
        $transcriptionFiles = Get-ChildItem -Path "cache\transcriptions" -File -ErrorAction SilentlyContinue
        if ($transcriptionFiles -and $transcriptionFiles.Count -gt 0) {
            Remove-Item -Path "cache\transcriptions\*" -Force -ErrorAction Stop
            Write-Host "   [OK] Deleted $($transcriptionFiles.Count) transcription cache file(s)" -ForegroundColor Green
        } else {
            Write-Host "   [INFO] No transcription cache files found" -ForegroundColor Gray
        }
    } else {
        Write-Host "   [INFO] Directory not found: cache\transcriptions" -ForegroundColor Gray
    }
} catch {
    Write-Host "   [ERROR] Error deleting transcription cache: $_" -ForegroundColor Red
}

Write-Host ""

# Step 3: Optional LLM cache deletion
$deleteLLMCache = Read-Host "Step 3: Delete LLM cache? (y/n)"
if ($deleteLLMCache -eq 'y' -or $deleteLLMCache -eq 'Y') {
    try {
        if (Test-Path "cache\llm_cache\llm_cache.db") {
            Remove-Item -Path "cache\llm_cache\llm_cache.db" -Force -ErrorAction Stop
            Write-Host "   [OK] Deleted LLM cache database" -ForegroundColor Green
        } else {
            Write-Host "   [INFO] LLM cache database not found" -ForegroundColor Gray
        }
    } catch {
        Write-Host "   [ERROR] Error deleting LLM cache: $_" -ForegroundColor Red
    }
} else {
    Write-Host "   [SKIP] Skipped LLM cache deletion" -ForegroundColor Gray
}

Write-Host ""
Write-Host "Local cleanup complete!" -ForegroundColor Green
Write-Host ""

# Step 4: Remind about Supabase cleanup
Write-Host "IMPORTANT: Database Cleanup Required" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Yellow
Write-Host ""
Write-Host "You still need to delete data from Supabase:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Go to: https://supabase.com/dashboard" -ForegroundColor White
Write-Host "2. Select your project" -ForegroundColor White
Write-Host "3. Go to SQL Editor" -ForegroundColor White
Write-Host "4. Run this SQL command:" -ForegroundColor White
Write-Host ""
Write-Host "   DELETE FROM interview_sessions;" -ForegroundColor Cyan
Write-Host ""
Write-Host "   (This will cascade delete all questions, answers, and evaluations)" -ForegroundColor Gray
Write-Host ""
Write-Host "5. Verify with:" -ForegroundColor White
Write-Host ""
Write-Host "   SELECT COUNT(*) FROM interview_sessions;" -ForegroundColor Cyan
Write-Host "   SELECT COUNT(*) FROM questions;" -ForegroundColor Cyan
Write-Host "   SELECT COUNT(*) FROM answers;" -ForegroundColor Cyan
Write-Host "   SELECT COUNT(*) FROM evaluations;" -ForegroundColor Cyan
Write-Host ""
Write-Host "   (All should return 0)" -ForegroundColor Gray
Write-Host ""

# Verification
Write-Host "Local Cleanup Verification" -ForegroundColor Cyan
Write-Host "==============================" -ForegroundColor Cyan
Write-Host ""

$userDataCount = 0
$backendDataCount = 0
$cacheCount = 0

if (Test-Path "data\users") {
    $userFiles = Get-ChildItem -Path "data\users" -Recurse -ErrorAction SilentlyContinue
    if ($userFiles) {
        $userDataCount = ($userFiles | Measure-Object).Count
    }
}
if (Test-Path "backend\data\users") {
    $backendFiles = Get-ChildItem -Path "backend\data\users" -Recurse -ErrorAction SilentlyContinue
    if ($backendFiles) {
        $backendDataCount = ($backendFiles | Measure-Object).Count
    }
}
if (Test-Path "cache\transcriptions") {
    $cacheFiles = Get-ChildItem -Path "cache\transcriptions" -File -ErrorAction SilentlyContinue
    if ($cacheFiles) {
        $cacheCount = ($cacheFiles | Measure-Object).Count
    }
}

$userColor = if ($userDataCount -eq 0) { "Green" } else { "Yellow" }
$backendColor = if ($backendDataCount -eq 0) { "Green" } else { "Yellow" }
$cacheColor = if ($cacheCount -eq 0) { "Green" } else { "Yellow" }

Write-Host "   User data files: $userDataCount" -ForegroundColor $userColor
Write-Host "   Backend data files: $backendDataCount" -ForegroundColor $backendColor
Write-Host "   Transcription cache files: $cacheCount" -ForegroundColor $cacheColor

if ($userDataCount -eq 0 -and $backendDataCount -eq 0 -and $cacheCount -eq 0) {
    Write-Host ""
    Write-Host "All local files cleaned successfully!" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "WARNING: Some files may still exist. Check the paths above." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Ready to start fresh testing!" -ForegroundColor Green
Write-Host ""
