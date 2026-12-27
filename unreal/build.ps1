# Run prepare.py before the first build. All paths are relative to this script
# except the engine installation, which is supplied by the caller.
param(
    [Parameter(Mandatory=$true)][string]$Unreal,
    [ValidateSet('all','editor','assets','ship','pack')][string]$Phase='all',
    [string]$Destination=(Join-Path $PSScriptRoot 'Packaged'),
    [int]$Jobs=6
)
$ErrorActionPreference='Stop'
$engine=(Resolve-Path -LiteralPath (Join-Path $Unreal 'Engine')).Path
$project=Join-Path $PSScriptRoot 'Cairn\Cairn.uproject'
$script=Join-Path $PSScriptRoot 'Cairn\Tools\Bake.py'
$archive=[System.IO.Path]::GetFullPath($Destination)

function Invoke-CairnBuildStep([string]$Step) {
    if ($Step -eq 'editor' -or $Step -eq 'ship') {
        $target=if ($Step -eq 'editor') { 'CairnEditor' } else { 'Cairn' }
        $config=if ($Step -eq 'editor') { 'Development' } else { 'Shipping' }
        & "$engine\Build\BatchFiles\Build.bat" $target Win64 $config "-Project=$project" -NoUBA "-MaxParallelActions=$Jobs" -WaitMutex
    } elseif ($Step -eq 'assets') {
        foreach ($name in 'Salt.json','sources.json','T_Sky_R.png','T_Catchment_R.png','T_34_N.png','T_35_A.jpg','T_35_N.png','T_35_R.png') {
            if (-not (Test-Path -LiteralPath "$PSScriptRoot\Maps\$name")) {
                throw "Missing $name. Run prepare.py before cooking assets."
            }
        }
        & "$engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$project" -run=pythonscript "-script=$script" -unattended -NoLiveCoding -nosplash -nosound -nullrhi -stdout
    } elseif ($Step -eq 'pack') {
        # Unreal can report a successful cook after substituting its default
        # material for a broken shader. Never publish a fallback surface.
        $shaderError = $null
        & "$engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -nop4 -utf8output -unattended -installed -nocompile -nocompileuat -skipbuildeditor -nocompileeditor "-project=$project" -target=Cairn -platform=Win64 -clientconfig=Shipping -skipbuild -cook -map=/Engine/Maps/Entry -stage -pak -iostore -compressed -archive "-archivedirectory=$archive" -nodebuginfo -unrealexe=UnrealEditor-Cmd.exe 2>&1 |
            ForEach-Object {
                if (-not $shaderError -and $_ -match 'Failed to compile Material|valid ShaderMap! Shadermap pointer is null|Default Material will be used in game') {
                    $shaderError = "$_"
                }
                $_
            }
        if ($shaderError) { throw "Do not distribute this build. $shaderError" }
    }
    if ($LASTEXITCODE -ne 0) { throw "Cairn $Step failed with exit code $LASTEXITCODE" }
}
if ($Phase -eq 'all') {
    foreach ($stepName in 'editor','assets','ship','pack') { Invoke-CairnBuildStep $stepName }
} else {
    Invoke-CairnBuildStep $Phase
}
