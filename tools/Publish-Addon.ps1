<#
  Publish-Addon.ps1 - puts an addon's newest version into Ken's Forever Addon Installer.

  The masters live in the addon's own (private) repo:
      <Repo>\store\<Folder>\store.json      title, tagline, description, features, how to use, what's new,
                                            savedData (what uninstalling its settings loses)
      <Repo>\store\<Folder>\cover.png       1440x480 cover (made by tools\make_covers.py)
      <Repo>\store\<Folder>\icon.png        the addon's icon
      <Repo>\store\<Folder>\screenshots\    in-game screenshots (.png/.jpg/.gif), shown in file-name order;
                                            GIFs play in installer 1.5+ (older ones show the first frame):
                                            aim for 10-15 s, up to 960 px wide, under 5 MB
  and the zip is the one made by that repo's Package-Addon.ps1:  <Repo>\dist\<Folder>-v<version>.zip

  This script:
      1. reads the version from <Folder>.toc and finds the matching dist zip
      2. copies the art and screenshots into this repo (art\<Folder>\)
      3. uploads the zip to a GitHub release here, tagged like the addon (e.g. lbb-v2.3)
      4. updates catalog.json (text from store.json + version, download link, checksum, size);
         picture addresses carry ?v=<fingerprint> so the installer's 12-hour picture cache
         fetches a changed picture on its next start
      5. commits and pushes this repo (unless -NoPush)
  The installer reads catalog.json, so players see the update next time they open it.

  Examples:
      pwsh -File C:\Projects\ForeverAddons\tools\Publish-Addon.ps1 -Repo C:\Projects\WoW_Addons\LittleBlackBook\Forever
      pwsh -File C:\Projects\ForeverAddons\tools\Publish-Addon.ps1 -Repo C:\Projects\WoW_Addons\SimpleFishingSwap\Forever -Folder SimpleFishingSwapForever
      ...\Publish-Addon.ps1 -All          (every addon listed in $AllRepos below)

  Needs: PowerShell 7 (pwsh), git, and gh signed in as Kendo-san.
  By Claude (Anthropic) and K. Smith (co-author).
#>
param(
    [string]$Repo,
    [string]$Folder,
    [switch]$All,
    [switch]$NoPush,
    [switch]$SkipUpload   # update text/art only, keep the current download
)
$ErrorActionPreference = 'Stop'
$Here = Split-Path -Parent $PSScriptRoot           # C:\Projects\ForeverAddons
$GitHubRepo = 'Kendo-san/ForeverAddons'
$AllRepos = @(
    'C:\Projects\WoW_Addons\SimpleFishingSwap\Forever', 'C:\Projects\WoW_Addons\LittleBlackBook\Forever', 'C:\Projects\WoW_Addons\RaidMarker\Forever',
    'C:\Projects\WoW_Addons\TurnInLedger\Forever', 'C:\Projects\WoW_Addons\PartySpotlight\Forever',
    'C:\Projects\WoW_Addons\AuctionLedger\Forever')

# Picture address with a fingerprint of its contents, e.g. art/TurnInLedger/icon.png?v=3f9a1c2e.
# The installer caches pictures by address for 12 hours, so a changed picture needs a new address
# to show up; GitHub ignores the ?v= part when serving the file.
function Get-ArtUrl([string]$relative) {
    $file = Join-Path $Here ($relative.Replace('/', [IO.Path]::DirectorySeparatorChar))
    if (-not (Test-Path $file)) { return $relative }
    $hash = (Get-FileHash $file -Algorithm SHA256).Hash.Substring(0, 8).ToLower()
    return "$($relative)?v=$hash"
}

function Publish-One([string]$repoPath, [string]$folder) {
    $store = Join-Path $repoPath "store\$folder"
    $meta = Get-Content (Join-Path $store 'store.json') -Raw -Encoding utf8 | ConvertFrom-Json
    $toc = Get-ChildItem $repoPath -Recurse -Filter "$folder.toc" -File |
        Where-Object { $_.FullName -notmatch '\\(dist|store|\.git|_ref)\\' -and $_.Directory.Name -eq $folder } |
        Select-Object -First 1
    if (-not $toc) { throw "No $folder.toc in $repoPath" }
    $ver = ((Select-String -Path $toc.FullName -Pattern '^##\s*Version:\s*(.+)$').Matches[0].Groups[1].Value).Trim()
    $zip = Join-Path $repoPath "dist\$folder-v$ver.zip"
    if (-not (Test-Path $zip)) { throw "Missing $zip - run that repo's tools\Package-Addon.ps1 first." }
    $tag = "$($meta.tagPrefix)-v$ver"
    Write-Host "== $folder $ver  ($tag)" -ForegroundColor Cyan

    # the zip must hold exactly the addon folder (what the installer checks too)
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $z = [IO.Compression.ZipFile]::OpenRead($zip)
    try {
        $bad = $z.Entries | Where-Object { ($_.FullName -replace '\\', '/').Split('/')[0] -ne $folder }
        if ($bad) { throw "$zip has files outside $folder\ : $($bad[0].FullName)" }
    } finally { $z.Dispose() }

    # art
    $art = Join-Path $Here "art\$folder"
    New-Item -ItemType Directory -Force (Join-Path $art 'screenshots') | Out-Null
    foreach ($n in 'icon.png', 'cover.png') {
        if (Test-Path (Join-Path $store $n)) { Copy-Item (Join-Path $store $n) (Join-Path $art $n) -Force }
    }
    Get-ChildItem (Join-Path $art 'screenshots') -File | Remove-Item
    $shots = @(Get-ChildItem (Join-Path $store 'screenshots') -File -ErrorAction SilentlyContinue |
        Where-Object { $_.Extension -match '^\.(png|jpe?g|gif)$' } | Sort-Object Name)
    foreach ($s in $shots) {
        Copy-Item $s.FullName (Join-Path $art "screenshots\$($s.Name)")
        if ($s.Extension -eq '.gif' -and $s.Length -gt 5MB) {
            Write-Warning ("{0} is {1:N1} MB: players wait for it to download. Aim for under 5 MB (shorter, smaller or fewer frames)." -f $s.Name, ($s.Length / 1MB))
        }
    }

    # upload
    $zipName = Split-Path $zip -Leaf
    $url = "https://github.com/$GitHubRepo/releases/download/$tag/$zipName"
    if (-not $SkipUpload) {
        $notes = if ($meta.whatsNew) { $meta.whatsNew } else { "$($meta.title) $ver for WoW: Forever." }
        gh release view $tag --repo $GitHubRepo *> $null
        if ($LASTEXITCODE -eq 0) {
            gh release upload $tag $zip --repo $GitHubRepo --clobber | Out-Host
        } else {
            gh release create $tag $zip --repo $GitHubRepo --title "$($meta.title) $ver" --notes $notes --latest=false | Out-Host
        }
        if ($LASTEXITCODE -ne 0) { throw "gh release failed for $tag" }
    }

    # catalog
    $catPath = Join-Path $Here 'catalog.json'
    $cat = Get-Content $catPath -Raw -Encoding utf8 | ConvertFrom-Json
    $entry = [ordered]@{
        folder      = $folder
        title       = $meta.title
        tagline     = $meta.tagline
        version     = $ver
        tag         = $tag
        zipUrl      = $url
        sha256      = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLower()
        size        = (Get-Item $zip).Length
        icon        = Get-ArtUrl "art/$folder/icon.png"
        cover       = Get-ArtUrl "art/$folder/cover.png"
        screenshots = @($shots | ForEach-Object { Get-ArtUrl "art/$folder/screenshots/$($_.Name)" })
        description = $meta.description
        features    = @($meta.features)
        howToUse    = $meta.howToUse
        worksWith   = $meta.worksWith
        whatsNew    = $meta.whatsNew
        credits     = $meta.credits
        savedData   = $meta.savedData
    }
    if ($SkipUpload) {
        $old = $cat.addons | Where-Object folder -eq $folder
        if ($old) { foreach ($k in 'version', 'tag', 'zipUrl', 'sha256', 'size') { $entry[$k] = $old.$k } }
    }
    $list = [System.Collections.ArrayList]@()
    $found = $false
    foreach ($a in $cat.addons) {
        if ($a.folder -eq $folder) { [void]$list.Add($entry); $found = $true } else { [void]$list.Add($a) }
    }
    if (-not $found) { [void]$list.Add($entry) }
    $cat.addons = $list
    $cat.updated = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
    ($cat | ConvertTo-Json -Depth 10) + "`n" | Set-Content $catPath -Encoding utf8NoBOM -NoNewline
    return "$folder $ver"
}

$done = @()
if ($All) {
    foreach ($r in $AllRepos) {
        foreach ($d in Get-ChildItem (Join-Path $r 'store') -Directory) { $done += Publish-One $r $d.Name }
    }
} elseif ($Repo) {
    $folders = if ($Folder) { @($Folder) } else { @(Get-ChildItem (Join-Path $Repo 'store') -Directory | ForEach-Object Name) }
    foreach ($f in $folders) { $done += Publish-One $Repo $f }
} else {
    Write-Host 'Give -Repo <addon repo folder> [-Folder <addon folder>], or -All.'; exit 1
}

git -C $Here add -A catalog.json art
git -C $Here diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
    git -C $Here commit -q -m "Publish $($done -join ', ')"
    if (-not $NoPush) { git -C $Here push -q }
}
Write-Host "Published: $($done -join ', ')" -ForegroundColor Green
