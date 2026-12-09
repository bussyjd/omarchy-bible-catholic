#!/usr/bin/env python3
"""Draw the website's install assets: icons, shortcut icons and iOS startup images.

    python3 tools/build_pwa_assets.py        (needs rsvg-convert, from librsvg)

Everything is the morning star of the splash, drawn from the SVG below, so the
set stays in step. It writes into web/icons/ and web/splash/ and prints the
<link rel="apple-touch-startup-image"> tags that web/index.html carries. The
install-sheet screenshots in web/screens/ are taken from the running site, not
drawn here. Run it again only when the mark or the colours change.
"""
import os
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ICONS = os.path.join(ROOT, "web", "icons")
SPLASH = os.path.join(ROOT, "web", "splash")
DARK, LIGHT = ("#0f0e0c", "#ece6da"), ("#f4efe4", "#211d17")

# The sigil on a 40-unit square: the dotted ring, the ring, the star.
def sigil(ink):
    return (f'<circle cx="20" cy="20" r="19" stroke="{ink}" stroke-opacity="0.3" stroke-width="0.7" stroke-dasharray="1.2 3.2"/>'
            f'<circle cx="20" cy="20" r="13" stroke="{ink}" stroke-opacity="0.5" stroke-width="0.7"/>'
            f'<path d="M20 12Q21.5 18.5 26.4 20Q21.5 21.5 20 28Q18.5 21.5 13.6 20Q18.5 18.5 20 12z" fill="{ink}"/>')


def placed(width, height, size, ink, body=None):
    scale = size / 40
    return (f'<g transform="translate({(width - size) / 2} {(height - size) / 2}) scale({scale})" fill="none">'
            f'{body or sigil(ink)}</g>')


def svg(width, height, inner, paper=None):
    back = f'<rect width="{width}" height="{height}" fill="{paper}"/>' if paper else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">{back}{inner}</svg>'


def png(path, source, width, height):
    subprocess.run(["rsvg-convert", "-w", str(width), "-h", str(height), "-o", path], input=source.encode(), check=True)


def write(path, text):
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text + "\n")


# The reader's own line icons (web/app/core.js), on a 24-unit square.
GLYPHS = {
    "today": '<path d="M12 3Q13.7 10.3 19.2 12Q13.7 13.7 12 21Q10.3 13.7 4.8 12Q10.3 10.3 12 3z" fill="{ink}"/>',
    "library": '<path d="M5 4.5h10.5A2.5 2.5 0 0 1 18 7v12.5H7.5A2.5 2.5 0 0 1 5 17z"/><path d="M5 17a2.5 2.5 0 0 1 2.5-2.5H18"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L20 20"/>',
}

# iPhones in portrait: CSS width, CSS height, pixel ratio.
PHONES = [
    (440, 956, 3),  # 16 Pro Max, 17 Pro Max
    (430, 932, 3),  # 14 Pro Max, 15 and 16 Plus, 15 Pro Max
    (428, 926, 3),  # 12 and 13 Pro Max, 14 Plus
    (420, 912, 3),  # Air
    (402, 874, 3),  # 16 Pro, 17, 17 Pro
    (393, 852, 3),  # 14 Pro, 15, 15 Pro, 16
    (390, 844, 3),  # 12, 13, 14, 16e
    (375, 812, 3),  # X, XS, 11 Pro, 12 and 13 mini
    (414, 896, 3),  # XS Max, 11 Pro Max
    (414, 896, 2),  # XR, 11
    (375, 667, 2),  # SE
]


def main():
    os.makedirs(SPLASH, exist_ok=True)
    paper, ink = DARK

    # The icon fills its square. The maskable one keeps the whole mark inside
    # the middle 80% (it reaches 52%), so any launcher's mask leaves it whole.
    icon = svg(512, 512, placed(512, 512, 320, ink), paper)
    maskable = svg(512, 512, placed(512, 512, 280, ink), paper)
    write(os.path.join(ICONS, "icon.svg"), icon)
    write(os.path.join(ICONS, "maskable.svg"), maskable)
    for size in (192, 512):
        png(os.path.join(ICONS, f"icon-{size}.png"), icon, size, size)
        png(os.path.join(ICONS, f"maskable-{size}.png"), maskable, size, size)
    png(os.path.join(ICONS, "apple-touch-icon.png"), icon, 180, 180)
    # Monochrome: only the alpha channel is read, so the rings are solid.
    mono = svg(512, 512, placed(512, 512, 320, "#fff").replace('stroke-opacity="0.3"', "").replace('stroke-opacity="0.5"', ""))
    write(os.path.join(ICONS, "monochrome.svg"), mono)
    png(os.path.join(ICONS, "monochrome-512.png"), mono, 512, 512)
    with open(os.path.join(ICONS, "favicon.svg"), encoding="utf-8") as handle:
        png(os.path.join(ICONS, "favicon-32.png"), handle.read(), 32, 32)

    for name, glyph in GLYPHS.items():
        body = (f'<g transform="translate(26 26) scale(1.8333)" fill="none" stroke="{ink}" stroke-width="1.6" '
                f'stroke-linecap="round" stroke-linejoin="round">{glyph.format(ink=ink)}</g>')
        if name == "today":
            body = body.replace(f'stroke="{ink}"', 'stroke="none"')
        png(os.path.join(ICONS, f"shortcut-{name}.png"), svg(96, 96, body, paper), 192, 192)

    # iOS shows a startup image only when its media query names the device
    # exactly, so there is one a size, in each scheme.
    tags = []
    for width, height, ratio in PHONES:
        for scheme, (back, fore) in (("light", LIGHT), ("dark", DARK)):
            w, h = width * ratio, height * ratio
            name = f"{w}x{h}-{scheme}.png"
            png(os.path.join(SPLASH, name), svg(w, h, placed(w, h, 96 * ratio, fore), back), w, h)
            tags.append(f'<link rel="apple-touch-startup-image" href="splash/{name}" media="(device-width: {width}px) and (device-height: {height}px) '
                        f'and (-webkit-device-pixel-ratio: {ratio}) and (orientation: portrait) and (prefers-color-scheme: {scheme})">')
    print("\n".join(tags))


if __name__ == "__main__":
    main()
