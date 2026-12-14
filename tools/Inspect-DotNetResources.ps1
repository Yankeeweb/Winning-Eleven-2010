<#
.SYNOPSIS
  Inspecciona recursos .NET embebidos de un ejecutable, en modo de solo lectura.
.DESCRIPTION
  Carga el ensamblado para leer su manifiesto, pero no invoca el punto de entrada
  ni ejecuta formularios. ResourceReader.GetResourceData obtiene el tipo y los
  bytes serializados sin acceder a Enumerator.Value ni deserializar objetos.
  Por defecto inspecciona el recurso Editeur.resources y busca claves de NUDAge.
.PARAMETER ExePath
  Ruta al ejecutable. Por defecto, PRO EVO Editing Studio 2010.exe junto al script.
.PARAMETER OutputDirectory
  Directorio donde se escriben los CSV y el informe.
.PARAMETER AllResources
  Inspecciona todos los recursos .resources embebidos, no solo Editeur.resources.
.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File .\Inspect-DotNetResources.ps1
#>
[CmdletBinding()]
param(
    [string]$ExePath = (Join-Path $PSScriptRoot '..\PRO EVO Editing Studio 2010.exe'),
    [string]$OutputDirectory = (Join-Path $PSScriptRoot '..\NUDAge_resource_audit'),
    [switch]$AllResources
)

$ErrorActionPreference = 'Stop'
$ExePath = [IO.Path]::GetFullPath($ExePath)
$OutputDirectory = [IO.Path]::GetFullPath($OutputDirectory)

if (-not (Test-Path -LiteralPath $ExePath -PathType Leaf)) {
    throw "No se encuentra el ejecutable: $ExePath"
}
New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null

$hash = (Get-FileHash -LiteralPath $ExePath -Algorithm SHA256).Hash
$assembly = [Reflection.Assembly]::LoadFrom($ExePath)
$manifestNames = @($assembly.GetManifestResourceNames())
$manifestRows = New-Object System.Collections.Generic.List[object]
$keyRows = New-Object System.Collections.Generic.List[object]
$candidateRows = New-Object System.Collections.Generic.List[object]
$errors = New-Object System.Collections.Generic.List[string]

foreach ($resourceName in $manifestNames) {
    $manifestRows.Add([pscustomobject]@{
        ResourceName = $resourceName
        IsDotNetResources = $resourceName.EndsWith('.resources', [StringComparison]::OrdinalIgnoreCase)
    })

    if (-not $resourceName.EndsWith('.resources', [StringComparison]::OrdinalIgnoreCase)) {
        continue
    }
    if (-not $AllResources -and $resourceName -notmatch '(^|\.)Editeur\.resources$') {
        continue
    }

    $stream = $null
    $memory = $null
    $reader = $null
    try {
        $stream = $assembly.GetManifestResourceStream($resourceName)
        if ($null -eq $stream) {
            throw 'GetManifestResourceStream devolvió null.'
        }

        $memory = New-Object IO.MemoryStream
        $stream.CopyTo($memory)
        $memory.Position = 0
        $reader = New-Object -TypeName System.Resources.ResourceReader -ArgumentList $memory
        $enumerator = $reader.GetEnumerator()

        while ($enumerator.MoveNext()) {
            $key = [string]$enumerator.Key
            $keyRows.Add([pscustomobject]@{
                ResourceName = $resourceName
                Key = $key
            })

            if ($key -notmatch 'NUDAge|(^|\.)(Minimum|Maximum)$|Age') {
                continue
            }

            $typeName = $null
            $rawData = $null
            $reader.GetResourceData($key, [ref]$typeName, [ref]$rawData)
            $hex = if ($null -eq $rawData) { '' } else {
                [BitConverter]::ToString($rawData).Replace('-', '')
            }

            $candidateRows.Add([pscustomobject]@{
                ResourceName = $resourceName
                Key = $key
                SerializedType = $typeName
                RawDataLength = if ($null -eq $rawData) { 0 } else { $rawData.Length }
                RawDataHex = $hex
            })
        }
    }
    catch {
        $errors.Add(('{0}: {1}' -f $resourceName, $_.Exception.Message))
    }
    finally {
        if ($null -ne $reader) { $reader.Close() }
        elseif ($null -ne $memory) { $memory.Dispose() }
        if ($null -ne $stream) { $stream.Dispose() }
    }
}

$manifestRows | Export-Csv -LiteralPath (Join-Path $OutputDirectory 'manifest_resources.csv') -NoTypeInformation -Encoding UTF8
$keyRows | Export-Csv -LiteralPath (Join-Path $OutputDirectory 'Editeur_resource_keys.csv') -NoTypeInformation -Encoding UTF8
$candidateRows | Export-Csv -LiteralPath (Join-Path $OutputDirectory 'NUDAge_candidates.csv') -NoTypeInformation -Encoding UTF8

$report = New-Object System.Collections.Generic.List[string]
$report.Add('PRO EVO Editing Studio 2010 — auditoría de recursos .NET')
$report.Add(('Ejecutable: {0}' -f $ExePath))
$report.Add(('SHA256: {0}' -f $hash))
$report.Add(('Recursos de manifiesto: {0}' -f $manifestNames.Count))
$report.Add(('Claves inspeccionadas: {0}' -f $keyRows.Count))
$report.Add(('Claves candidatas: {0}' -f $candidateRows.Count))
$report.Add('')
$report.Add('Recursos .resources:')
foreach ($row in $manifestRows | Where-Object { $_.IsDotNetResources }) {
    $report.Add(('  ' + $row.ResourceName))
}
$report.Add('')
$report.Add('Coincidencias NUDAge/Age/Minimum/Maximum:')
foreach ($row in $candidateRows) {
    $report.Add(('  [{0}] {1} | {2} | {3} bytes | {4}' -f $row.ResourceName, $row.Key, $row.SerializedType, $row.RawDataLength, $row.RawDataHex))
}
if ($errors.Count -gt 0) {
    $report.Add('')
    $report.Add('Errores:')
    foreach ($item in $errors) { $report.Add(('  ' + $item)) }
}
$reportPath = Join-Path $OutputDirectory 'audit_report.txt'
[IO.File]::WriteAllLines($reportPath, $report, [Text.Encoding]::UTF8)

Write-Host ('SHA256: {0}' -f $hash)
Write-Host ('Recursos de manifiesto: {0}' -f $manifestNames.Count)
Write-Host ('Claves Editeur inspeccionadas: {0}' -f $keyRows.Count)
Write-Host ('Coincidencias candidatas: {0}' -f $candidateRows.Count)
Write-Host ('Informe: {0}' -f $reportPath)
if ($errors.Count -gt 0) {
    Write-Warning ('Se registraron {0} errores; revisar audit_report.txt.' -f $errors.Count)
}
