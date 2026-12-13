# Ken's Forever Addons

Free addons for **World of Warcraft: Forever**, by Claude (Anthropic) and K. Smith.

The easy way to get them is **Ken's Forever Addon Installer (Beta)**: download `ForeverAddonInstaller.exe` from the [latest installer release](https://github.com/Kendo-san/ForeverAddons/releases?q=fai-v), run it, and click Install next to the addons you want. It finds your WoW: Forever folder, and it shows when there's an update.

> Windows may say "Windows protected your PC" because the installer isn't code-signed yet. Click **More info**, then **Run anyway**.

You can also download any addon's zip from [Releases](https://github.com/Kendo-san/ForeverAddons/releases) and copy the folder inside it to
`World of Warcraft\_forever_\Interface\AddOns\`.

| Addon | What it does |
|---|---|
| Simple Fishing Swap | One button swaps your fishing pole and gear for your weapons, and back |
| Little Black Book Forever | An address book for mail, whispers and group invites |
| Simple Raid Marker | A 3x3 bar of raid target markers |
| Turn-In Ledger | A Ready tab on the quest log listing quests you can turn in |
| Simple Party Spotlight | Class-colored arrows over your party in a crowd |
| Auction Ledger Forever | Sold and unsold gold totals on your Auctions tab |

## What's in this repo

- `catalog.json`: the list the installer reads (names, versions, descriptions, download links, checksums).
- `art/<Addon>/`: icon, cover and screenshots shown in the installer. The masters live in each addon's own repo under `store/<Addon>/`.
- Releases: one per addon version (tag like `lbb-v2.3`) with the addon zip, and one per installer version (`fai-v1.0`) with the exe.
- `tools/Publish-Addon.ps1`: copies an addon's art and text from its repo, uploads its zip and updates `catalog.json`.
- `tools/make_covers.py`: draws the cover art into each addon repo's `store/` folder.
