param(
    [string]$BaseUrl = "http://127.0.0.1:8000",
    [Parameter(Mandatory = $true)]
    [string]$Username,
    [Parameter(Mandatory = $true)]
    [string]$Password,
    [int]$ProductId = 1,
    [int]$Qty = 1,
    [switch]$DoCheckout
)

$ErrorActionPreference = "Stop"

function Step($title) {
    Write-Host ""
    Write-Host "=== $title ===" -ForegroundColor Cyan
}

function Show-Json($obj) {
    $obj | ConvertTo-Json -Depth 8
}

try {
    $session = New-Object Microsoft.PowerShell.Commands.WebRequestSession

    Step "1) Login"
    $loginBody = @{
        username = $Username
        password = $Password
    } | ConvertTo-Json

    $login = Invoke-RestMethod `
        -Uri "$BaseUrl/accounts/api/login/" `
        -Method Post `
        -Body $loginBody `
        -ContentType "application/json; charset=utf-8" `
        -WebSession $session
    Show-Json $login

    Step "2) Me"
    $me = Invoke-RestMethod `
        -Uri "$BaseUrl/accounts/api/me/" `
        -Method Get `
        -WebSession $session
    Show-Json $me

    Step "3) Cart (before add)"
    $cartBefore = Invoke-RestMethod `
        -Uri "$BaseUrl/orders/api/cart/" `
        -Method Get `
        -WebSession $session
    Show-Json $cartBefore

    Step "4) Add to cart"
    $addBody = @{
        prod_id = $ProductId
        qty = $Qty
    } | ConvertTo-Json

    $add = Invoke-RestMethod `
        -Uri "$BaseUrl/orders/api/cart/add/" `
        -Method Post `
        -Body $addBody `
        -ContentType "application/json; charset=utf-8" `
        -WebSession $session
    Show-Json $add

    Step "5) Cart (after add)"
    $cartAfter = Invoke-RestMethod `
        -Uri "$BaseUrl/orders/api/cart/" `
        -Method Get `
        -WebSession $session
    Show-Json $cartAfter

    if ($DoCheckout) {
        Step "6) Checkout"
        $checkout = Invoke-RestMethod `
            -Uri "$BaseUrl/orders/api/checkout/" `
            -Method Post `
            -Body "{}" `
            -ContentType "application/json; charset=utf-8" `
            -WebSession $session
        Show-Json $checkout

        Step "7) History"
        $history = Invoke-RestMethod `
            -Uri "$BaseUrl/orders/api/history/" `
            -Method Get `
            -WebSession $session
        Show-Json $history
    } else {
        Write-Host ""
        Write-Host "Skipping checkout/history (use -DoCheckout to enable)." -ForegroundColor Yellow
    }

    Step "8) Logout"
    $logout = Invoke-RestMethod `
        -Uri "$BaseUrl/accounts/api/logout/" `
        -Method Post `
        -Body "{}" `
        -ContentType "application/json; charset=utf-8" `
        -WebSession $session
    Show-Json $logout

    Write-Host ""
    Write-Host "API flow completed successfully." -ForegroundColor Green
}
catch {
    Write-Host ""
    Write-Host "API flow failed:" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    if ($_.ErrorDetails.Message) {
        Write-Host $_.ErrorDetails.Message -ForegroundColor DarkRed
    }
    exit 1
}
