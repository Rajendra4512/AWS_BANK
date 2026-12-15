$ErrorActionPreference = "Stop"
$Container = "aws-bank-app"

# Fix the single Python type error
$Script = $Script.Replace(
    'backup_path = DB + ".pre_admin_reset"',
    'backup_path = str(DB) + ".pre_admin_reset"'
)

if ($Script -notmatch 'backup_path = str\(DB\)') {
    throw "Script correction not found. No changes made."
}

$TempFile = Join-Path $env:TEMP "aws_bank_reset_admin.py"

try {
    [System.IO.File]::WriteAllText($TempFile, $Script)

    docker cp $TempFile "${Container}:/srv/data/aws_bank_reset_admin.py"
    if ($LASTEXITCODE -ne 0) { throw "Script copy failed" }

    $Secure = Read-Host "Enter NEW admin password" -AsSecureString
    $Ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Secure)

    try {
        $Plain = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($Ptr)
        if ($Plain.Length -lt 12) { throw "Password must have at least 12 characters" }

        $AppDir = (docker inspect $Container --format '{{.Config.WorkingDir}}').Trim()
        if (-not $AppDir) { $AppDir = "/app" }

        $Plain | docker exec -i `
            -e "PYTHONPATH=$AppDir" `
            -e "AWS_BANK_RESET_USER=$Admin" `
            $Container python /srv/data/aws_bank_reset_admin.py

        if ($LASTEXITCODE -ne 0) { throw "Password reset failed" }
    }
    finally {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($Ptr)
        Remove-Variable Plain -ErrorAction SilentlyContinue
    }
}
finally {
    Remove-Item $TempFile -ErrorAction SilentlyContinue
    docker exec $Container rm -f /srv/data/aws_bank_reset_admin.py | Out-Null
}