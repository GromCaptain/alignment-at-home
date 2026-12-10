# SPDX-License-Identifier: Apache-2.0
$ErrorActionPreference = 'Stop'
Add-Type -Path @((Join-Path $PSScriptRoot 'Quiet.cs'),(Join-Path $PSScriptRoot 'Book.cs')) -CompilerOptions '/optimize'
Add-Type -Path (Join-Path $PSScriptRoot 'Front.cs') -CompilerOptions '/optimize'
while ($null -ne ($line = [Console]::ReadLine())) {
    $parts = $line.Split(' ')
    $x = [long[]]$parts[1..($parts.Length-1)]
    if ($parts[0] -eq 'lower') {
        $v = [Quiet]::Solve($x[0],$x[1],$x[2],$x[3],$x[4],$x[5],$x[6],$x[7],$null)
    } elseif ($parts[0] -eq 'upper') {
        $v = [Front]::Solve($x[0],$x[1],$x[2],$x[3],$x[4],$x[5],$x[6],$x[7])
    } elseif ($parts[0] -eq 'book') {
        $book = [Book]::new($x[0],$x[1],$x[2],$x[3],$x[4],$x[5],$x[6],$x[7])
        $v = $book.Value
    } elseif ($parts[0] -eq 'get') {
        $v = $book.Get($x[0],$x[1],$x[2])
    } else { throw 'unknown job' }
    [Console]::WriteLine($v)
}
