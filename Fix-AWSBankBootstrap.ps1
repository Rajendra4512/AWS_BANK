# Repairs the EBS volume identity lookup in AWS_BANK Terraform user_data template.
# Local-only: does NOT run terraform apply or modify EC2/EBS.
$ErrorActionPreference = 'Stop'
$root = 'C:\Users\raj45\OneDrive\Desktop\AWS_BANK_project\AWS_BANK_git_sync'
$file = Join-Path $root 'infra\aws\user_data.sh.tftpl'
if (-not (Test-Path -LiteralPath $file)) { throw "Missing template: $file" }
Set-Location $root
$original = [System.IO.File]::ReadAllText($file)
$backup = "$file.backup_$(Get-Date -Format yyyyMMdd_HHmmss)"
Copy-Item -LiteralPath $file -Destination $backup
$pattern = '(?s)resolve_data_volume\(\) \{.*?\r?\n\}\r?\n(?=\r?\nfor \(\(attempt=1;)'
$replacement = @'
resolve_data_volume() {
  DEVICE_LINKS=()
  local candidate resolved serial
  local -A unique_devices=()
  # All /dev/disk/by-id aliases must collapse to one physical disk.
  while IFS= read -r candidate; do
    [[ -L "$candidate" ]] || continue
    resolved=$(readlink -f "$candidate") || continue
    [[ -b "$resolved" ]] || continue
    unique_devices["$resolved"]=1
  done < <(find /dev/disk/by-id -maxdepth 1 -type l -name "*$${VOLUME_SUFFIX}*" -print 2>/dev/null)

  # If no by-id match, compare the normalized EBS serial on whole disks.
  if [[ $${#unique_devices[@]} -eq 0 ]]; then
    for candidate in /dev/nvme*n1 /dev/xvd*; do
      [[ -b "$candidate" ]] || continue
      serial=$(lsblk -dn -o SERIAL "$candidate" 2>/dev/null | tr -d '[:space:]-')
      [[ "$serial" == "$VOLUME_SUFFIX" ]] && unique_devices["$candidate"]=1
    done
  fi
  if [[ $${#unique_devices[@]} -eq 1 ]]; then
    DEVICE_LINKS=("$${!unique_devices[@]}")
    return 0
  fi
  return 1
}
'@
$matchesFound = [regex]::Matches($original, $pattern).Count
if ($matchesFound -ne 1) { throw "Expected exactly one resolve_data_volume function, found $matchesFound. Backup: $backup" }
$updated = [regex]::Replace($original, $pattern, [System.Text.RegularExpressions.MatchEvaluator]{ param($m) $replacement + "`n" }, 1)
# Preserve the file's original newline style.
if ($original.Contains("`r`n")) { $updated = $updated -replace '(?<!`r)`n', "`r`n" }
[System.IO.File]::WriteAllText($file, $updated, (New-Object System.Text.UTF8Encoding($false)))
Write-Host "Backup: $backup" -ForegroundColor Green
Write-Host 'Updated EBS device resolution. No AWS resources changed.' -ForegroundColor Green
terraform -chdir=infra/aws fmt -check
if ($LASTEXITCODE -ne 0) { throw 'Terraform fmt check failed.' }
terraform -chdir=infra/aws validate
if ($LASTEXITCODE -ne 0) { throw 'Terraform validate failed.' }
Write-Host 'Review source diff:' -ForegroundColor Cyan
git diff -- infra/aws/user_data.sh.tftpl
Write-Host 'NEXT: Inspect terraform plan before any apply. Changing EC2 user_data may replace the instance.' -ForegroundColor Yellow
