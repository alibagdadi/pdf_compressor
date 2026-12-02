$ErrorActionPreference = "Stop"

$exePath = Join-Path $PSScriptRoot "..\dist\PDFCompressor.exe"
$exePath = [System.IO.Path]::GetFullPath($exePath)
$certificatePath = $env:CODE_SIGNING_CERT_PATH
$certificatePassword = $env:CODE_SIGNING_CERT_PASSWORD
$certificateSubject = $env:CODE_SIGNING_CERT_SUBJECT

if (-not (Test-Path $exePath)) {
    throw "Executable not found: $exePath. Build the Windows executable first."
}

$signTool = Get-Command signtool.exe -ErrorAction SilentlyContinue
if (-not $signTool) {
    throw "SignTool was not found. Install the Windows SDK and make sure signtool.exe is on PATH."
}

$signArguments = @(
    "sign",
    "/fd", "SHA256",
    "/tr", "http://timestamp.digicert.com",
    "/td", "SHA256"
)

if (-not [string]::IsNullOrWhiteSpace($certificatePath)) {
    if (-not (Test-Path $certificatePath)) {
        throw "Code-signing certificate file not found: $certificatePath"
    }
    $signArguments += @("/f", $certificatePath)
    if (-not [string]::IsNullOrWhiteSpace($certificatePassword)) {
        $signArguments += @("/p", $certificatePassword)
    }
}
elseif (-not [string]::IsNullOrWhiteSpace($certificateSubject)) {
    # Use a certificate installed in the Windows certificate store. This mode
    # can work with hardware-backed keys when the token middleware is installed.
    $signArguments += @("/s", "My", "/n", $certificateSubject)
}
else {
    throw "Set CODE_SIGNING_CERT_PATH for a PFX file or CODE_SIGNING_CERT_SUBJECT for a certificate in the Windows certificate store."
}

$signArguments += $exePath
& $signTool.Source @signArguments
if ($LASTEXITCODE -ne 0) {
    throw "SignTool could not sign the executable. Exit code: $LASTEXITCODE"
}

& $signTool.Source verify /pa /v $exePath
if ($LASTEXITCODE -ne 0) {
    throw "Signature verification failed. Exit code: $LASTEXITCODE"
}

Write-Host "Successfully signed and verified: $exePath"
