# Simple HTTP Server for Windows PowerShell
# Run this script to start the server

$port = 8080
$root = $PSScriptRoot
if (-not $root) { $root = Get-Location }

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "   Quran App Server Starting..." -ForegroundColor Green  
Write-Host "============================================" -ForegroundColor Green
Write-Host ""

# Get local IP address
$ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.InterfaceAlias -notlike "*Loopback*" -and $_.IPAddress -notlike "169.*" } | Select-Object -First 1).IPAddress

Write-Host "Server running at:" -ForegroundColor Yellow
Write-Host ""
Write-Host "  Local:   http://localhost:$port" -ForegroundColor Cyan
if ($ip) {
    Write-Host "  Network: http://${ip}:$port" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Share the Network URL with others on same WiFi!" -ForegroundColor Green
}
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Gray
Write-Host ""

# Content types
$mimeTypes = @{
    ".html" = "text/html; charset=utf-8"
    ".css"  = "text/css; charset=utf-8"
    ".js"   = "application/javascript; charset=utf-8"
    ".json" = "application/json; charset=utf-8"
    ".png"  = "image/png"
    ".jpg"  = "image/jpeg"
    ".jpeg" = "image/jpeg"
    ".gif"  = "image/gif"
    ".svg"  = "image/svg+xml"
    ".ico"  = "image/x-icon"
    ".mp3"  = "audio/mpeg"
    ".woff" = "font/woff"
    ".woff2" = "font/woff2"
}

# Try to create HTTP listener with network access, fall back to localhost
$listener = New-Object System.Net.HttpListener
$networkMode = $false

try {
    $listener.Prefixes.Add("http://+:$port/")
    $listener.Start()
    $networkMode = $true
    Write-Host "Network access ENABLED - Others can connect!" -ForegroundColor Green
} catch {
    $listener = New-Object System.Net.HttpListener
    try {
        $listener.Prefixes.Add("http://localhost:$port/")
        $listener.Start()
        Write-Host "Running in LOCAL mode only" -ForegroundColor Yellow
        Write-Host "To enable network access, run SETUP-NETWORK.bat as Administrator" -ForegroundColor Yellow
    } catch {
        Write-Host "Error: Port $port is in use. Close other apps and try again." -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit
    }
}

Write-Host ""

while ($listener.IsListening) {
    try {
        $context = $listener.GetContext()
        $request = $context.Request
        $response = $context.Response
        
        $localPath = $request.Url.LocalPath
        if ($localPath -eq "/") { $localPath = "/index.html" }
        
        $filePath = Join-Path $root $localPath.TrimStart("/")
        
        if (Test-Path $filePath -PathType Leaf) {
            $extension = [System.IO.Path]::GetExtension($filePath).ToLower()
            $contentType = $mimeTypes[$extension]
            if (-not $contentType) { $contentType = "application/octet-stream" }
            
            $response.ContentType = $contentType
            $response.Headers.Add("Access-Control-Allow-Origin", "*")
            
            $content = [System.IO.File]::ReadAllBytes($filePath)
            $response.ContentLength64 = $content.Length
            $response.OutputStream.Write($content, 0, $content.Length)
            
            Write-Host "$(Get-Date -Format 'HH:mm:ss') - 200 - $localPath" -ForegroundColor Green
        } else {
            $response.StatusCode = 404
            $message = [System.Text.Encoding]::UTF8.GetBytes("404 - File not found")
            $response.OutputStream.Write($message, 0, $message.Length)
            Write-Host "$(Get-Date -Format 'HH:mm:ss') - 404 - $localPath" -ForegroundColor Red
        }
        
        $response.Close()
    } catch {
        Write-Host "Error: $_" -ForegroundColor Red
    }
}

$listener.Stop()
