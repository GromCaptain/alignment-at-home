# SPDX-License-Identifier: Apache-2.0
$ErrorActionPreference = 'Stop'
Add-Type -Path (Join-Path $PSScriptRoot 'Fast.cs') -CompilerOptions '/optimize'
while ($null -ne ($line = [Console]::ReadLine())) {
    $parts = $line.Split(' ')
    $x = [long[]]$parts[1..($parts.Length-1)]
    if ($parts[0] -eq 'lower') {
        [Console]::WriteLine([Fast]::Lower($x))
    } elseif ($parts[0] -eq 'upper') {
        [Console]::WriteLine([Fast]::Upper($x[0],$x[1],$x[2],$x[3],$x[4],$x[5],$x[6],$x[7]))
    } else { throw 'unknown calculation' }
}
