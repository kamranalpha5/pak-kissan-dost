"""Patch lims-kisaan-dost.html for the APK build (v1.1 - v1.3):
1. Bottom nav: safe-area padding so Android gesture bar never covers it.
2. Body: bottom padding grows with the safe-area inset.
3. Header: proper SVG wheat logo (same mark as the app icon).
4. Back button: go Home first, exit only from Home (Capacitor App plugin).
5. Mera Khet: auto-locate current location on every visit (v1.2).
6. Land marking: visible pins without image files (v1.3) — Leaflet's default marker PNGs 404 in the APK/share page, so taps looked dead.
7. Bemari checker: ticked symptom highlights + selected-count (v1.3).
8. Footer credit: "Powered by Kamran Automation" + rights line (v1.3).
Fails loudly if any anchor is missing so a bad patch never ships silently.
"""
import re

P = "lims-kisaan-dost.html"
s = open(P, encoding="utf-8").read()


def rep(old, new, name):
    global s
    assert old in s, "NOT FOUND: " + name
    assert s.count(old) == 1, "NOT UNIQUE: " + name
    s = s.replace(old, new)
    print("patched:", name)


# 1. bottom nav safe-area
rep("box-shadow:0 -2px 10px rgba(0,0,0,.08)}",
    "box-shadow:0 -2px 10px rgba(0,0,0,.08);padding-bottom:env(safe-area-inset-bottom,0px)}",
    "nav safe-area")

# 2. body bottom padding follows the safe-area inset
rep("line-height:1.7;padding-bottom:96px}",
    "line-height:1.7;padding-bottom:calc(96px + env(safe-area-inset-bottom,0px))}",
    "body padding")

# 3a. logo CSS next to the header rule
rep("header.top h1{margin:0;font-size:1.9rem}",
    "header.top h1{margin:0;font-size:1.9rem}\n      .logo{width:44px;height:44px;vertical-align:-11px;margin-left:4px}",
    "logo css")

# 3b. header logo (regex so the emoji in the old heading cannot break the match)
LOGO_SVG = ('<svg class="logo" viewBox="0 0 64 64" aria-hidden="true">'
            '<circle cx="32" cy="32" r="30" fill="#F2B705"/>'
            '<path d="M32 14 L32 56" stroke="#1B5E20" stroke-width="3.5" stroke-linecap="round"/>'
            '<g fill="#1B5E20">'
            '<ellipse cx="32" cy="12" rx="4" ry="7"/>'
            '<ellipse cx="24" cy="20" rx="4" ry="7" transform="rotate(-30 24 20)"/>'
            '<ellipse cx="40" cy="20" rx="4" ry="7" transform="rotate(30 40 20)"/>'
            '<ellipse cx="24" cy="31" rx="4" ry="7" transform="rotate(-30 24 31)"/>'
            '<ellipse cx="40" cy="31" rx="4" ry="7" transform="rotate(30 40 31)"/>'
            '<ellipse cx="25" cy="42" rx="4" ry="6" transform="rotate(-30 25 42)"/>'
            '<ellipse cx="39" cy="42" rx="4" ry="6" transform="rotate(30 39 42)"/>'
            '</g></svg>')
NEW_H1 = "<h1>" + LOGO_SVG + " Pak Kissan Dost</h1>"
s2, n = re.subn(r"<h1>.*?</h1>", NEW_H1, s, count=1)
assert n == 1, "h1 not found exactly once"
s = s2
print("patched: header logo")

# 4a. track the current page inside go()
rep('    function go(id){\n      document.querySelectorAll("section.page")',
    '    var currentPg = "home";\n    function go(id){\n      currentPg = id;\n      document.querySelectorAll("section.page")',
    "currentPg tracker")

# 4b. Android back-button listener right after go()
rep('      if(id==="home"){ renderHome(); }\n    }\n\n    /* ---------- weather (Open-Meteo, live) ---------- */',
    '      if(id==="home"){ renderHome(); }\n    }\n\n'
    '    /* ---------- Android back button (Capacitor) ---------- */\n'
    '    try{\n'
    '      if(window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.App){\n'
    '        window.Capacitor.Plugins.App.addListener("backButton", function(){\n'
    '          if(currentPg !== "home"){ go("home"); }\n'
    '          else { window.Capacitor.Plugins.App.exitApp(); }\n'
    '        });\n'
    '      }\n'
    '    }catch(e){}\n\n'
    '    /* ---------- weather (Open-Meteo, live) ---------- */',
    "back button")

# 5. auto-locate when opening Mera Khet (v1.2)
rep('      if(id==="khet" && map){ setTimeout(function(){ map.invalidateSize(); }, 200); }',
    '      if(id==="khet" && map){ setTimeout(function(){ map.invalidateSize(); }, 200); setTimeout(function(){ var b=$("locateBtn"); if(b) b.click(); }, 500); }',
    "auto-locate on khet")

# 6. land marking: visible pins without image files (v1.3)
rep('        markers.push(L.marker(e.latlng).addTo(map));',
        '        markers.push(L.circleMarker(e.latlng, {radius:9, color:"#D32F2F", weight:3, fillColor:"#FF5722", fillOpacity:.9}).addTo(map));',
        "land-marking pins")

# 7a. bemari: highlight a ticked symptom (v1.3)
rep('      .sym input{width:22px;height:22px;min-height:0;vertical-align:middle;margin-left:8px;accent-color:var(--green-700)}',
        '      .sym input{width:22px;height:22px;min-height:0;vertical-align:middle;margin-left:8px;accent-color:var(--green-700)}\n      .sym.on{background:#E8F5E9;border-color:#2E7D32}',
        "bemari selected css")

# 7b. bemari: selected-symptom counter (v1.3)
rep('          <div id="bmSyms"></div>',
        '          <div id="bmSyms"></div>\n          <p id="bmCount" style="font-weight:700;color:var(--green-900);margin:6px 0 0"></p>',
        "bemari counter")

# 7c. bemari: toggle highlight + counter on tick (v1.3)
rep('    bmSel.onchange = renderSyms; renderSyms();',
        '    bmSel.onchange = renderSyms; renderSyms();\n'
        '    $("bmSyms").addEventListener("change", function(e){ var l = e.target.closest ? e.target.closest("label") : null; if(l) l.classList.toggle("on", e.target.checked); var n = document.querySelectorAll("#bmSyms input:checked").length; var c = $("bmCount"); if(c) c.textContent = n ? "منتخب علامات: " + n : ""; });',
        "bemari tick highlight")

# 8. footer credit (v1.3)
rep('      </footer>',
        '        <p><b>Powered by Kamran Automation</b></p>\n        <p>All rights reserved to Kamran Automation</p>\n      </footer>',
        "footer credit")

open(P, "w", encoding="utf-8").write(s)

    print("OK, all patches applied")
