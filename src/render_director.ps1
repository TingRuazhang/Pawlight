param([string[]]$Shots=@('fair','flight','pavilion','wheel','skate','interior','bake','beanie'),[ValidateSet('gpu','cpu')][string]$Device='gpu',[int]$Threads=12)
$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
# 优先使用环境变量 BLENDER_BIN，未设置时默认调用系统 PATH 中的 blender
$blender = if ($env:BLENDER_BIN) { $env:BLENDER_BIN } else { 'blender' }
$jobs=@{
    fair=@('gala',19,480); flight=@('gala',24,352)
    wheel=@('gala',21,160); pavilion=@('gala',23,185); skate=@('gala',20,214)
    interior=@('room',21,0);bake=@('tales',21,0);beanie=@('tales',20,0)
    album=@('album',18,1091)
    orb=@('crystal',26,687);letters=@('letters',23,0)
}
$groups=@{
    interior=[ordered]@{crown=144;lockets=180;fable=233;ribbon=205;sleepy=224;timetable=165;home=230;hush=185}
    bake=[ordered]@{icing=196;drops=143;windows=169;cocoa=180;biscuit=144}
    beanie=[ordered]@{cap=166;robin=134}
    letters=[ordered]@{opening=199;signed=230}
}
$folder='render/winter/extra'
foreach($shot in $Shots){
    $set,$samples,$total=$jobs[$shot]
    if(!$set){throw "No such shot $shot"}
    $log="render/winter/$($shot)_direct.log"
    if($total){$ids=[ordered]@{};$ids[$shot]=$total}else{$ids=$groups[$shot]}
    $count=($ids.Values|Measure-Object -Sum).Sum
    Write-Output "$(Get-Date -Format o) $shot $Device $count"
    if($shot -eq 'letters'){
        # A completed CPU negative can be used as a whole take. Do not mix
        # partially rendered exposures or touch an existing main sequence.
        foreach($key in $ids.Keys){
            $spare="render/winter/letter_spare/$key"
            $mainFolder="$folder/$key"
            if((Test-Path -LiteralPath $spare) -and !(Test-Path -LiteralPath $mainFolder)){
                $frames=@(Get-ChildItem -LiteralPath $spare -File -Filter '*.png'|Where-Object {$_.Length -gt 10000})
                if($frames.Count -eq $ids[$key] -and (Test-Path -LiteralPath "$spare.ready")){
                    New-Item -ItemType Directory -Force -Path $mainFolder | Out-Null
                    foreach($image in $frames){Copy-Item -LiteralPath $image.FullName -Destination $mainFolder}
                    Write-Output "Using complete $key negative, $($frames.Count) exposures"
                }
            }
        }
    }
    if($set -eq 'room'){
        & $blender -b -t $Threads --factory-startup --disable-autoexec --python-exit-code 1 -P src/winter_closeups.py -- ($ids.Keys -join ',') 1920 $samples $Device extra *> $log
    }else{
        & $blender -b -t $Threads --factory-startup --disable-autoexec --python-exit-code 1 -P src/winter_sets.py -- $set 1920 $samples $Device extra $shot *> $log
    }
    if($LASTEXITCODE){Get-Content $log -Tail 14;throw "Render failed $shot"}
    foreach($name in $ids.Keys){
        $n=$ids[$name]
        if((Get-ChildItem "$folder/$name" -Filter '*.png').Count -ne $n){throw "Missing frames for $name"}
        $file="$folder/$name.mp4"
        & ffmpeg -y -v error -framerate 60 -start_number 0 -i "$folder/$name/%04d.png" -c:v libx264 -threads 8 -preset fast -crf 15 -pix_fmt yuv420p -movflags +faststart -an $file
        if($LASTEXITCODE){throw "Encoding failed $name"}
        $a=(& ffprobe -v error -select_streams v -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames -of json $file | ConvertFrom-Json).streams[0]
        if($a.width -ne 1920 -or $a.height -ne 1080 -or $a.avg_frame_rate -ne '60/1' -or [int]$a.nb_frames -ne $n){throw "Size/rate/count mismatch $name $($a|ConvertTo-Json)"}
        if ($name -in @('fair','flight','pavilion','wheel','skate','album','orb','opening','signed')) {
            Copy-Item -LiteralPath $file -Destination "web/winter/$name.mp4"
            python src/publish_winter.py
        }
        Write-Output "ok $name $n"
    }
}

