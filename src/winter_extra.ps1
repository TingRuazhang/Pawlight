param([string[]]$Shots=@('roll0','roll1'),[ValidateSet('cpu','gpu')][string]$Device='gpu',[int]$Threads=8)
$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
# 优先使用环境变量 BLENDER_BIN，未设置时默认调用系统 PATH 中的 blender
$blender = if ($env:BLENDER_BIN) { $env:BLENDER_BIN } else { 'blender' }
$jobs=@{
    roll0=@('yard',18,90,940,632);roll1=@('yard',18,84,918,1010)
    station=@('express',20,720,1920,476)
    engine=@('express',24,225,1920,1080);mail=@('express',23,136,1920,1080)
    bridge=@('express',23,345,1920,1080)
    lake=@('lake',22,480,1920,1080);aurora=@('lake',21,315,1920,1080)
}
New-Item -ItemType Directory -Force -Path 'render/winter/extra','web/winter' | Out-Null
foreach($name in $Shots){
    $set,$samples,$total,$width,$height=$jobs[$name]
    if(!$total){throw "No such shot $name"}
    $dir='render/winter/extra'
    $log="render/winter/$($name)_extra.log"
    Write-Output "$(Get-Date -Format o) $name $Device"
    & $blender -b -t $Threads --factory-startup --disable-autoexec --python-exit-code 1 -P src/winter_sets.py -- $set 1920 $samples $Device extra $name *> $log
    if($LASTEXITCODE){Get-Content $log -Tail 14;throw "Render failed $name"}
    if((Get-ChildItem "$dir/$name" -Filter '*.png').Count -ne $total){throw "Missing frames for $name"}
    $file="$dir/$name.mp4"
    & ffmpeg -y -v error -framerate 60 -start_number 0 -i "$dir/$name/%04d.png" -c:v libx264 -threads 7 -preset fast -crf 15 -pix_fmt yuv420p -movflags +faststart -an $file
    if($LASTEXITCODE){throw "Encoding failed $name"}
    $a=(& ffprobe -v error -select_streams v -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames -of json $file | ConvertFrom-Json).streams[0]
    if($a.width -ne $width -or $a.height -ne $height -or $a.avg_frame_rate -ne '60/1' -or [int]$a.nb_frames -ne $total){throw "Size/rate/count mismatch $name $($a|ConvertTo-Json)"}
    if ($name -in @('station','roll0','roll1','lake')) {Copy-Item -LiteralPath $file -Destination "web/winter/$name.mp4"}
    Write-Output "ok $name $total"
}
