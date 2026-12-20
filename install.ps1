# 苏苏星芒树 · install.ps1
# 把本仓库（= 一个豆包技能）安装到本机技能目录。
# 用法：
#   .\install.ps1                 # 安装到默认豆包技能目录
#   .\install.ps1 -Dest "D:\skills\susu-xingmangtree"
#   .\install.ps1 -Force          # 目标已存在时先备份成 .bak-时间戳 再覆盖

param(
    [string]$Dest,
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$src = Split-Path -Parent $MyInvocation.MyCommand.Path

if (-not $Dest -or $Dest.Trim() -eq '') {
    $Dest = Join-Path $env:USERPROFILE 'AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\susu-xingmangtree'
}

Write-Host "源目录 : $src"
Write-Host "目标   : $Dest"

foreach ($need in @('SKILL.md', 'scripts\susu_tree.py', 'vendor\shiguang-christmas-tree\scripts\deploy_tree.py')) {
    if (-not (Test-Path -LiteralPath (Join-Path $src $need))) {
        throw "仓库不完整，缺少 $need。请重新 git clone。"
    }
}

if (Test-Path -LiteralPath $Dest) {
    $existing = @(Get-ChildItem -LiteralPath $Dest -Force)
    if ($existing.Count -gt 0) {
        if (-not $Force) {
            throw "目标目录已存在且非空：$Dest`n确认要覆盖请加 -Force（会先自动备份）。"
        }
        $backup = "$Dest.bak-" + (Get-Date -Format 'yyyyMMdd-HHmmss')
        Move-Item -LiteralPath $Dest -Destination $backup
        Write-Host "已备份旧目录 -> $backup"
    }
}

New-Item -ItemType Directory -Path $Dest -Force | Out-Null

# 复制除 .git 之外的全部内容
$robocopy = Join-Path $env:SystemRoot 'System32\robocopy.exe'
if (Test-Path -LiteralPath $robocopy) {
    & $robocopy $src $Dest /E /XD .git /NFL /NDL /NJH /NJS /NP | Out-Null
    $code = $LASTEXITCODE
    if ($code -ge 8) { throw "robocopy 复制失败，退出码 $code" }
} else {
    Get-ChildItem -LiteralPath $src -Force | Where-Object { $_.Name -ne '.git' } | ForEach-Object {
        Copy-Item -LiteralPath $_.FullName -Destination $Dest -Recurse -Force
    }
}

$py = $null
foreach ($cand in @('python', 'py', 'python3')) {
    $cmd = Get-Command $cand -ErrorAction SilentlyContinue
    if ($cmd) { $py = $cmd.Source; break }
}

Write-Host ""
Write-Host "安装完成：$Dest" -ForegroundColor Green
if ($py) {
    Write-Host "Python : $py"
    Write-Host "下一步 : python `"$Dest\scripts\susu_tree.py`" --photos-dir `"<照片文件夹>`" --headline `"<你的标题>`""
} else {
    Write-Host "未检测到 Python 3，请先安装 https://www.python.org/downloads/ 后重试。" -ForegroundColor Yellow
}
