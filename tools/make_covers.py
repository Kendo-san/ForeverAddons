# make_covers.py - builds the cover art (cover.png, 1440x480) and the Turn-In Ledger icon
# from HTML, into each addon's private repo: C:\Projects\<Repo>\store\<Folder>\ (the masters;
# tools\Publish-Addon.ps1 copies them here to art\<Folder>\), in the style of the Simple Fishing Swap ad
# (night blue #0B1A24, gold #E8B64C, Cinzel headings, Inter body, hand-drawn icons,
# no Blizzard art). Renders with headless Chrome.
#   python tools\make_covers.py            (all)    python tools\make_covers.py TurnInLedger
# By Claude (Anthropic) and K. Smith.
import os, subprocess, sys, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECTS = os.path.dirname(ROOT)
REPO = {"SimpleFishingSwapForever": "SimpleFishingSwap", "LittleBlackBookForever": "LittleBlackBookForever",
        "SimpleRaidMarkerForever": "RaidMarkerForever", "TurnInLedger": "TurnInLedgerForever",
        "SimplePartySpotlightForever": "PartySpotlightForever"}

def store(folder, *rest):
    return os.path.join(PROJECTS, REPO[folder], "store", folder, *rest)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
GOLD = "#E8B64C"

# small 24x24 stroke icons (drawn here, like the ad)
ICON = {
    "pole":    '<path d="M3 21 L17 5"/><path d="M17 5 L17 14"/><path d="M17 14 a2.5 2.5 0 1 1 -2.5 2.5"/><path d="M3 21 h5"/>',
    "sword":   '<path d="M14.5 3 H21 V9.5 L10 20.5 L3.5 14 Z"/><path d="M6 17 L3 20"/><path d="M8 13 l3 3"/>',
    "swap":    '<path d="M4 8 h13"/><path d="M14 4 l4 4 l-4 4"/><path d="M20 16 h-13"/><path d="M10 12 l-4 4 l4 4"/>',
    "shield":  '<path d="M12 3 l7 3 v5 c0 5 -3.5 8 -7 10 c-3.5 -2 -7 -5 -7 -10 v-5 z"/><path d="M9 12 l2 2 l4 -4"/>',
    "pin":     '<path d="M12 21 s-6 -6.5 -6 -11 a6 6 0 0 1 12 0 c0 4.5 -6 11 -6 11 z"/><circle cx="12" cy="10" r="2.2"/>',
    "sound":   '<path d="M4 9 h4 l5 -4 v14 l-5 -4 h-4 z"/><path d="M16.5 9 a4 4 0 0 1 0 6"/><path d="M19 6.5 a7.5 7.5 0 0 1 0 11"/>',
    "mail":    '<rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="M3.5 7 l8.5 6 l8.5 -6"/>',
    "chat":    '<path d="M4 5 h16 v11 h-9 l-5 4 v-4 h-2 z"/><path d="M8 10 h8"/><path d="M8 13 h5"/>',
    "invite":  '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20 c0 -4 3 -6 6.5 -6 s6.5 2 6.5 6"/><path d="M19 8 v6"/><path d="M16 11 h6"/>',
    "book":    '<path d="M5 4 h11 a2 2 0 0 1 2 2 v14 h-11 a2 2 0 0 1 -2 -2 z"/><path d="M5 18 a2 2 0 0 1 2 -2 h11"/><path d="M18 7 h2"/><path d="M18 11 h2"/><path d="M18 15 h2"/>',
    "users":   '<circle cx="8" cy="8" r="3"/><circle cx="16.5" cy="9" r="2.5"/><path d="M2.5 19 c0 -3.5 2.5 -5.5 5.5 -5.5 s5.5 2 5.5 5.5"/><path d="M14.5 14 c3.5 -0.5 6.5 1.2 6.5 5"/>',
    "skull":   '<path d="M12 3 c-4.5 0 -7.5 3 -7.5 7 c0 2.5 1.2 4 2.5 5 v3 h10 v-3 c1.3 -1 2.5 -2.5 2.5 -5 c0 -4 -3 -7 -7.5 -7 z"/><circle cx="9" cy="10.5" r="1.6"/><circle cx="15" cy="10.5" r="1.6"/><path d="M10 18 v3"/><path d="M14 18 v3"/>',
    "star":    '<path d="M12 3 l2.7 5.6 l6.1 0.9 l-4.4 4.3 l1 6.1 l-5.4 -2.9 l-5.4 2.9 l1 -6.1 l-4.4 -4.3 l6.1 -0.9 z"/>',
    "grid":    '<rect x="3" y="3" width="5" height="5" rx="1"/><rect x="9.5" y="3" width="5" height="5" rx="1"/><rect x="16" y="3" width="5" height="5" rx="1"/><rect x="3" y="9.5" width="5" height="5" rx="1"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/><rect x="16" y="9.5" width="5" height="5" rx="1"/><rect x="3" y="16" width="5" height="5" rx="1"/><rect x="9.5" y="16" width="5" height="5" rx="1"/><rect x="16" y="16" width="5" height="5" rx="1"/>',
    "keys":    '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M7 10 h1"/><path d="M11 10 h2"/><path d="M16 10 h1"/><path d="M7 14 h10"/>',
    "flag":    '<path d="M5 21 v-17"/><path d="M5 4 h12 l-2.5 4 l2.5 4 h-12"/>',
    "quest":   '<path d="M9 9 a3 3 0 1 1 4.5 2.6 c-1 .6 -1.5 1.3 -1.5 2.4 v.5"/><circle cx="12" cy="18" r="0.6"/><circle cx="12" cy="12" r="9.5"/>',
    "check":   '<rect x="3.5" y="3.5" width="17" height="17" rx="3"/><path d="M8 12 l3 3 l5 -6"/>',
    "map":     '<path d="M3 6 l6 -2 l6 2 l6 -2 v14 l-6 2 l-6 -2 l-6 2 z"/><path d="M9 4 v14"/><path d="M15 6 v14"/>',
    "list":    '<path d="M9 6 h11"/><path d="M9 12 h11"/><path d="M9 18 h11"/><path d="M4 6 h1"/><path d="M4 12 h1"/><path d="M4 18 h1"/>',
    "arrow":   '<path d="M12 21 v-10"/><path d="M6 11 l6 -7 l6 7 z"/>',
    "crown":   '<path d="M3 8 l4.5 4 l4.5 -7 l4.5 7 l4.5 -4 l-2 10 h-14 z"/>',
    "eye":     '<path d="M2 12 c3 -5 6.5 -7 10 -7 s7 2 10 7 c-3 5 -6.5 7 -10 7 s-7 -2 -10 -7 z"/><circle cx="12" cy="12" r="3"/>',
    "palette": '<path d="M12 3 a9 9 0 1 0 0 18 c1.5 0 2 -1 2 -2 c0 -1.5 -1 -1.8 -1 -3 c0 -1 .8 -1.8 2 -1.8 h2.5 a3.5 3.5 0 0 0 3.5 -3.5 c0 -4.3 -4 -7.7 -9 -7.7 z"/><circle cx="7.5" cy="11" r="1"/><circle cx="10" cy="7" r="1"/><circle cx="15" cy="7.5" r="1"/>',
}

def svg(name, color, size=34, sw=1.8):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICON[name]}</svg>')

COVERS = {
  "SimpleFishingSwapForever": dict(
    title="Simple Fishing Swap", accent="#4CC3D9", icon="icon.png",
    head='From the line to the fight in <em>one click.</em>',
    sub="Swap your fishing pole and gear for your weapons, and back again.",
    big=[("pole", "Fishing", "Best pole, hat, boots and gloves on", "#4CC3D9", "#10263A", "#1E4256"),
         ("sword", "Combat", "Weapons back in hand, one click", "#F06A4F", "#2A1714", "#5A2A22")],
    tiles=[("shield", "BoE-safe swaps"), ("pin", "Shareable pool pins"), ("sound", "Fishing sound levels")]),
  "LittleBlackBookForever": dict(
    title="Little Black Book", accent="#D98CB3", icon="icon.png",
    head='Your friends, <em>one click</em> away.',
    sub="An address book for mail, whispers and group invites.",
    big=[("mail", "Mail", "Pick a contact, the address fills in", "#D98CB3", "#2A1726", "#55304A"),
         ("chat", "Whisper", "Whisper or invite with one click", "#4CC3D9", "#10263A", "#1E4256")],
    tiles=[("users", "Groups and alts"), ("book", "Class icons"), ("invite", "Right-click to add")]),
  "SimpleRaidMarkerForever": dict(
    title="Simple Raid Marker", accent="#F06A4F", icon="icon.png",
    head='Every marker, <em>one click</em> away.',
    sub="A 3x3 bar of raid target markers for your screen.",
    big=[("skull", "Targets", "Click a marker, it's on your target", "#F06A4F", "#2A1714", "#5A2A22"),
         ("flag", "World", "Right-click to mark the ground", "#4CC3D9", "#10263A", "#1E4256")],
    tiles=[("keys", "Numpad keys"), ("chat", "Chat notes"), ("grid", "Drag to rearrange")]),
  "TurnInLedger": dict(
    title="Turn-In Ledger", accent="#7FD18B", icon="icon.png",
    head='Every finished quest, <em>ready</em> to hand in.',
    sub="A Ready tab for the quest log on your world map.",
    big=[("check", "Ready", "Only the quests you can turn in", "#7FD18B", "#14261A", "#2C4A33"),
         ("pin", "Waypoints", "One click to the turn-in NPC", "#4CC3D9", "#10263A", "#1E4256")],
    tiles=[("list", "Grouped by zone"), ("map", "Map pin or TomTom"), ("quest", "Works with Questie")]),
  "SimplePartySpotlightForever": dict(
    title="Simple Party Spotlight", accent="#7AA7FF", icon="icon.png",
    head='Find your party in <em>any crowd.</em>',
    sub="Class-colored arrows over your party, everyone else faded out.",
    big=[("arrow", "Arrows", "A class-colored arrow over each member", "#7AA7FF", "#121F3A", "#26406A"),
         ("crown", "Leader", "Gold chevrons over the party leader", GOLD, "#2A2212", "#5A4A22")],
    tiles=[("palette", "Class-colored names"), ("eye", "Fade other players"), ("swap", "On-screen toggle")]),
}

PAGE = """<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
html,body{{margin:0;background:#0B1A24}}
.c{{width:1440px;height:480px;box-sizing:border-box;padding:56px 64px;display:flex;align-items:center;gap:56px;
   background:#0B1A24;color:#EAF2F5;font-family:Inter,system-ui,sans-serif;position:relative;overflow:hidden}}
.waves{{position:absolute;left:0;bottom:0}}
.l{{flex:0 0 640px;display:flex;flex-direction:column;gap:20px;position:relative}}
.brand{{display:flex;align-items:center;gap:16px}}
.brand img{{width:60px;height:60px;border-radius:10px;display:block;image-rendering:auto}}
.brand span{{font-family:Cinzel,serif;font-weight:700;font-size:27px;letter-spacing:.06em;color:#F4E6C4}}
h1{{margin:0;font-family:Cinzel,serif;font-weight:800;font-size:54px;line-height:1.08;color:#F4E6C4}}
h1 em{{font-style:normal;color:{accentGold}}}
p{{margin:0;font-size:22px;line-height:1.45;color:#C9D7DE}}
.by{{font-size:16px;color:#9FB4BF}}
.r{{flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:18px;position:relative}}
.big{{display:flex;gap:18px}}
.card{{flex:1 1 0;display:flex;flex-direction:column;gap:8px;padding:22px 24px;border-radius:18px}}
.card b{{font-family:Cinzel,serif;font-weight:700;font-size:27px}}
.card span{{font-size:18px;line-height:1.4;color:#C9D7DE}}
.tiles{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}}
.tile{{display:flex;align-items:center;gap:12px;padding:15px 16px;border-radius:12px;background:#10263A;
   font-weight:600;font-size:17px;color:#F4E6C4}}
</style></head><body><div class="c">
<svg class="waves" width="1440" height="160" viewBox="0 0 1440 160">
 <path d="M0 70 C 120 45, 240 95, 360 70 S 600 45, 720 70 S 960 95, 1080 70 S 1320 45, 1440 70" fill="none" stroke="#12303F" stroke-width="2"/>
 <path d="M0 105 C 120 80, 240 130, 360 105 S 600 80, 720 105 S 960 130, 1080 105 S 1320 80, 1440 105" fill="none" stroke="#12303F" stroke-width="2"/>
 <path d="M0 140 C 120 115, 240 165, 360 140 S 600 115, 720 140 S 960 165, 1080 140 S 1320 115, 1440 140" fill="none" stroke="#12303F" stroke-width="2"/>
</svg>
<div class="l">
 <div class="brand"><img src="{icon}"><span>{title}</span></div>
 <h1>{head}</h1>
 <p>{sub}</p>
 <span class="by">A free addon for WoW: Forever · By Claude (Anthropic) &amp; K. Smith</span>
</div>
<div class="r">
 <div class="big">{big}</div>
 <div class="tiles">{tiles}</div>
</div>
</div></body></html>"""

def card(ic, name, text, color, bg, border):
    return (f'<div class="card" style="background:{bg};border:1px solid {border}">{svg(ic, color, 36)}'
            f'<b style="color:{color}">{html.escape(name)}</b><span>{html.escape(text)}</span></div>')

def tile(ic, text):
    return f'<div class="tile">{svg(ic, GOLD, 24, 1.9)}{html.escape(text)}</div>'

# Turn-In Ledger has no icon of its own: a ledger page with a gold "?" in the same style
TIL_ICON = """<!doctype html><html><body style="margin:0;background:transparent">
<svg width="128" height="128" viewBox="0 0 128 128">
 <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#173246"/><stop offset="1" stop-color="#0B1A24"/></linearGradient></defs>
 <rect x="2" y="2" width="124" height="124" rx="20" fill="url(#g)" stroke="#2C5368" stroke-width="3"/>
 <path d="M30 22 h56 a8 8 0 0 1 8 8 v74 h-56 a8 8 0 0 1 -8 -8 z" fill="#F4E6C4"/>
 <path d="M30 96 a8 8 0 0 1 8 -8 h56" fill="none" stroke="#C9B48A" stroke-width="3"/>
 <path d="M94 34 h8" stroke="#7FD18B" stroke-width="5" stroke-linecap="round"/>
 <path d="M94 50 h8" stroke="#7FD18B" stroke-width="5" stroke-linecap="round"/>
 <path d="M51 47 a11 11 0 1 1 16.5 9.5 c-3.5 2 -5.5 4.5 -5.5 8.5 v2" fill="none" stroke="#C8901E" stroke-width="7" stroke-linecap="round"/>
 <circle cx="62" cy="78" r="4.2" fill="#C8901E"/>
</svg></body></html>"""

def render(html_path, png_path, w, h):
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--default-background-color=00000000", "--virtual-time-budget=8000",
                    f"--window-size={w},{h}", f"--screenshot={png_path}", "file:///" + html_path.replace("\\", "/")],
                   check=True, capture_output=True)
    print("rendered", png_path)

def main(only):
    if not only or "TurnInLedger" in only:
        os.makedirs(store("TurnInLedger", "source"), exist_ok=True)
        p = store("TurnInLedger", "source", "icon.html")
        open(p, "w", encoding="utf-8").write(TIL_ICON)
        render(p, store("TurnInLedger", "icon.png"), 128, 128)
    for folder, c in COVERS.items():
        if only and folder not in only:
            continue
        icon = "file:///" + store(folder, c["icon"]).replace("\\", "/")
        page = PAGE.format(accentGold=GOLD, icon=icon, title=html.escape(c["title"]), head=c["head"],
                           sub=html.escape(c["sub"]), big="".join(card(*b) for b in c["big"]),
                           tiles="".join(tile(*t) for t in c["tiles"]))
        os.makedirs(store(folder, "source"), exist_ok=True)
        p = store(folder, "source", "cover.html")
        open(p, "w", encoding="utf-8").write(page)
        render(p, store(folder, "cover.png"), 1440, 480)

if __name__ == "__main__":
    main(sys.argv[1:])
