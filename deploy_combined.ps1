# PulseGuard Combined Single-Repo Vercel Deployment Script
# This script deploys both the frontend and backend under a single domain in Vercel.

$ErrorActionPreference = "Stop"

Write-Host "=============================================" -ForegroundColor Cyan
Write-Host "  Checking Vercel Login Status..." -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan

try {
    $whoami = npx vercel whoami 2>&1
    Write-Host "Logged in as: $whoami" -ForegroundColor Green
} catch {
    Write-Host "Error: You are not logged in to Vercel." -ForegroundColor Red
    Write-Host "Please login first by running: npx vercel login" -ForegroundColor Yellow
    Write-Host "After logging in, run this script again." -ForegroundColor Yellow
    Exit
}

Write-Host ""
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host "  Database Configuration" -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host "Please provide your PostgreSQL database URL (e.g. Neon or Supabase):" -ForegroundColor Gray
$dbUrl = Read-Host "Database URL"
if ([string]::IsNullOrWhiteSpace($dbUrl)) {
    Write-Host "Database URL cannot be empty." -ForegroundColor Red
    Exit
}

Write-Host ""
Write-Host "Please create a secure Migration Secret (to run migrations securely):" -ForegroundColor Gray
$migrationSecret = Read-Host "Migration Secret"
if ([string]::IsNullOrWhiteSpace($migrationSecret)) {
    Write-Host "Migration Secret cannot be empty." -ForegroundColor Red
    Exit
}

# Generate a JWT Secret
$jwtSecret = [Guid]::NewGuid().ToString()

Write-Host ""
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host "  Linking & Deploying Combined Project..." -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan

Write-Host "Linking Vercel project..." -ForegroundColor Gray
npx vercel link --yes --project pulseguard

Write-Host "Configuring Environment Variables..." -ForegroundColor Gray
echo $dbUrl | npx vercel env add DATABASE_URL production
echo $migrationSecret | npx vercel env add MIGRATION_SECRET production
echo $jwtSecret | npx vercel env add JWT_SECRET production
echo "*" | npx vercel env add ALLOWED_ORIGINS production

Write-Host "Deploying frontend and backend as a single Vercel project..." -ForegroundColor Gray
$projectUrl = npx vercel --prod --yes
Write-Host "Project deployed successfully!" -ForegroundColor Green

# 3. Trigger Database Migration
Write-Host ""
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host "  Running Database Migrations & Seeding..." -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host "Sending request to database migration endpoint..." -ForegroundColor Gray

# Wait 5 seconds to ensure Vercel backend serverless functions are active
Start-Sleep -Seconds 5

# Extract domain (remove protocol and trailing slashes if Vercel CLI output contains them)
$cleanProjectUrl = $projectUrl.Trim()
if (-not $cleanProjectUrl.StartsWith("http")) {
    $cleanProjectUrl = "https://" + $cleanProjectUrl
}

$migrateUrl = "$cleanProjectUrl/health/migrate"
Write-Host "Target URL: $migrateUrl" -ForegroundColor Gray

$headers = @{
    "X-Migration-Secret" = $migrationSecret
}

try {
    $response = Invoke-RestMethod -Uri $migrateUrl -Method Post -Headers $headers
    Write-Host "Migrations response: $($response.detail)" -ForegroundColor Green
} catch {
    Write-Host "Warning: Automated migration trigger failed: $_" -ForegroundColor Yellow
    Write-Host "You can trigger it manually later by making a POST request to: $migrateUrl" -ForegroundColor Yellow
    Write-Host "With header: X-Migration-Secret = $migrationSecret" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=============================================" -ForegroundColor Green
Write-Host "  PulseGuard Combined Deployment Completed!" -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Green
Write-Host "Deployment URL (Frontend & API): $cleanProjectUrl" -ForegroundColor Cyan
Write-Host ""
Write-Host "Default Admin Credentials:" -ForegroundColor Yellow
Write-Host "Email:    admin@example.com" -ForegroundColor Yellow
Write-Host "Password: admin123" -ForegroundColor Yellow
Write-Host "=============================================" -ForegroundColor Green
