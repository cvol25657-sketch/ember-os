import sys
def scheme(name, win, view, btn, fg, dim, sel):
    s = f"[General]\nName={name}\nColorScheme={name}\n"
    for sec, bg in [("Window", win), ("View", view), ("Button", btn), ("Tooltip", view), ("Complementary", win), ("Header", btn), ("Selection", sel)]:
        f = "255,255,255" if sec == "Selection" else fg
        s += f"\n[Colors:{sec}]\nBackgroundNormal={bg}\nBackgroundAlternate={btn if sec!='Selection' else sel}\nForegroundNormal={f}\nForegroundInactive={dim}\nForegroundActive=0,150,230\nForegroundLink=0,132,214\nForegroundVisited=130,90,200\nForegroundNegative=218,68,83\nForegroundNeutral=230,150,0\nForegroundPositive=30,160,90\nDecorationFocus=40,185,245\nDecorationHover=90,210,255\n"
    s += f"\n[WM]\nactiveBackground={btn}\nactiveForeground={fg}\ninactiveBackground={win}\ninactiveForeground={dim}\n"
    open(f"{sys.argv[1]}/usr/share/color-schemes/{name}.colors", "w").write(s)
scheme("AquaLight", "240,249,255", "255,255,255", "222,241,253", "14,42,66", "95,125,145", "20,145,220")
scheme("AquaDark", "14,30,46", "8,20,33", "24,48,70", "232,246,255", "135,165,185", "24,125,190")
