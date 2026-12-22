param([int]$Threads=5,[int]$Samples=34,[string[]]$Angles=@('choir-amber-polar-rose','crown-amber-polar-rose','avenue-amber-rose','colonnade-amber-polar-rose'))
$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
# 优先使用环境变量 BLENDER_BIN，未设置时默认调用系统 PATH 中的 blender
$blender = if ($env:BLENDER_BIN) { $env:BLENDER_BIN } else { 'blender' }
foreach($shot in $Angles){
    $view=$shot.Split('-')[0]
    $log="render/winter/concert_$view.log"
    Write-Output "$(Get-Date -Format o) $shot"
    & $blender -b -t $Threads --factory-startup --disable-autoexec --python-exit-code 1 -P src/winter_sets.py -- parade 1920 $Samples cpu "parade/$view" $shot *> $log
    if($LASTEXITCODE){Get-Content $log -Tail 10;throw "Camera test failed $view"}
    foreach($plate in @(($shot.Split('-')|Select-Object -Skip 1)) + @('xyz')){
        $filename="render/winter/parade/$view/$plate.png"
        if (!(Test-Path -LiteralPath $filename) -or ((Get-Item -LiteralPath $filename).Length -lt 240000)){
            throw "Output incomplete $filename"
        }
    }
    Write-Output "$(Get-Date -Format o) complete $view"
}
python -u src/winter_concert.py --proof
if($LASTEXITCODE){throw 'Proof set failed'}
