param([string[]]$Shots=@('gift0','gift1','gift2','gift3','gift4','hearth','fireworks','outside','bell','entry'))
$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
# 优先使用环境变量 BLENDER_BIN，未设置时默认调用系统 PATH 中的 blender
$blender = if ($env:BLENDER_BIN) { $env:BLENDER_BIN } else { 'blender' }
$jobs=@{
    gift0=@(18,210);gift1=@(18,210);gift2=@(18,210);gift3=@(19,270);gift4=@(18,270)
    hearth=@(12,210);fireworks=@(20,240);outside=@(23,310);bell=@(23,450);entry=@(23,840)
}
New-Item -ItemType Directory -Force -Path 'render/winter','web/winter' | Out-Null
foreach($name in $Shots){
    $samples,$count=$jobs[$name]
    if(!$count){throw "Unexpected shot $name"}
    $folder=if($name -in @('outside','bell','entry')){'arrival'}else{$name}
    $filename="web/winter/$folder.mp4"
    if(Test-Path -LiteralPath $filename){continue}
    $log="render/winter/$name.log"
    Write-Output "$(Get-Date -Format o)  $name"
    if ($name.StartsWith('gift')) {
        & $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/winter_gift.py -- $name.Substring(4) $samples *> $log
    } else {
        & $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/winter_shots.py -- $name $samples *> $log
    }
    if ($LASTEXITCODE) {Get-Content $log -Tail 16;throw "Render failed $name"}
    if($name -in @('outside','bell')){continue}
    if((Get-ChildItem "render/winter/$folder" -Filter '*.png').Count -ne $count){throw "Frames missing for $name"}
    $tmp="render/winter/$folder.next.mp4"
    & ffmpeg -y -loglevel error -framerate 60 -i "render/winter/$folder/%04d.png" -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p -movflags +faststart -an $tmp
    if ($LASTEXITCODE){throw "Encode failed $name"}
    $q=& ffprobe -v error -select_streams v -show_entries stream=codec_name,avg_frame_rate,nb_frames,duration -of json $tmp | ConvertFrom-Json
    if($q.streams[0].avg_frame_rate -ne '60/1' -or [int]$q.streams[0].nb_frames -ne $count){throw "Wrong frame count for $name"}
    Copy-Item -LiteralPath $tmp -Destination $filename
    Write-Output "ok $name $count"
}
