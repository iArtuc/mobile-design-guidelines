#!/usr/bin/env python3
"""List hardcoded design values and high-confidence UI flags in mobile code.

Usage: python3 -I scan.py PATH [PATH ...] [--tokens PATH] [--limit N]

Reads SwiftUI/UIKit, Compose, Android layout XML, Flutter and React Native source.
Hits are candidates for review, not violations. Never changes a file.
"""
import argparse
import json
import os
import re
import sys
from bisect import bisect
from collections import defaultdict
from pathlib import Path

LANG = {".swift": "swift", ".kt": "kt", ".dart": "dart", ".xml": "xml",
        ".ts": "ts", ".tsx": "ts", ".js": "ts", ".jsx": "ts"}
SKIP_DIRS = {"node_modules", "pods", "carthage", "deriveddata", "build", "dist", "vendor", "coverage",
             "test", "tests", "androidtest", "__tests__", "__mocks__", "e2e", "fixtures", "generated"}
SKIP_FILE = re.compile(r"(\.g|\.freezed|\.gr|\.generated|\.gen|\.d|\.min)\.\w+$|"
                       r"([._-]test|[._-]spec|[._-]stories|Tests?|Spec|Previews?)\.\w+$")
# A file is a token file by its own name or by sitting in a theme/tokens folder.
TOKEN_STEM = re.compile(r"theme|(?:^|design|colou?r|spacing|_|-)tokens?$|colou?rs?$|palette|typograph|spacing|dimens?$|dimensions|radii|"
                        r"text_?(?:styles?|variants?)$|app_?styles?$|elevations?$|fonts?$|^(?:type|shapes?|metrics)$", re.I)
COMPONENT = re.compile(r"@Composable\s+(?:\w+\s+)*fun\s+[A-Z]|:\s*(?:some\s+)?View\s*\{|\bextends\s+(?:State|Consumer|Hook)\w*Widget\b|</?[A-Z]\w*[^<>]*/?>\s*[;)<\n]")
TOKEN_DIR = {"theme", "themes", "theming", "tokens", "design-tokens", "designtokens"}

NUM = r"-?\d+(?:\.\d+)?"
CSS_NAMES = ("white|black|red|green|blue|gray|grey|orange|yellow|purple|pink|brown|cyan|magenta|teal|navy|"
             "silver|gold|lightgray|lightgrey|darkgray|darkgrey|tomato|crimson|coral|salmon|indigo|violet")

COLOR = {
    # SwiftUI's named colours (.red, .blue) adapt to dark mode; only white and black are fixed.
    "swift": r"\b(?:UI|NS)?Color\(\s*(?:hex|red|white|hue|displayP3Red|rgb|\.sRGB|\.displayP3)\b[^()]*\)|#colorLiteral\([^()]*\)|"
             r"\b(?:Color|UIColor)\.(?:white|black)\b|(?<=[(\s])\.(?:white|black)\b(?=\s*[,)])",
    "kt": r"\bColor\(\s*0x[0-9a-fA-F_]+\s*\)|\bColor\(\s*(?:red\s*=\s*)?\d[^()]*\)|parseColor\(\s*\"#\w+\"\s*\)|"
          r"\bColor\.(?:White|Black|Red|Green|Blue|Gray|LightGray|DarkGray|Yellow|Cyan|Magenta)\b",
    "dart": r"\bColor\(\s*0x[0-9a-fA-F]+\s*\)|\bColor\.from(?:RGBO|ARGB)\([^()]*\)|\bCupertinoColors\.(?:white|black)\b|"
            r"\bColors\.(?!transparent\b)\w+(?:\.shade\d+|\[\d+\])?",
    "xml": r"(?<=\")#[0-9a-fA-F]{3,8}(?=\")|@android:color/(?!transparent)\w+",
    "ts": r"(?<=['\"`])(?<!\bto=.)(?<!href=.)#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?=['\"`])|\b(?:rgb|hsl)a?\([^()$]*\)|(?<=-\[)#[0-9a-fA-F]{3,8}(?=\])|"
          r"(?i:(?<=color: ['\"])|(?<=color=['\"])|(?<=color:['\"]))(?:" + CSS_NAMES + r")(?=['\"])",
}
# (category, pattern whose group 1 is the number)
VALUES = {
    "swift": [("spacing", rf"\.padding\(\s*(?:(?:\.\w+|\[[^\]]*\])\s*,\s*)?({NUM})\s*\)"),
              ("spacing", rf"\bspacing:\s*({NUM})"), ("spacing", rf"\bconstant:\s*({NUM})"),
              ("font size", rf"\b(?:size|ofSize):\s*({NUM})"),
              ("radius", rf"\bcornerRadius(?:\(|:|\s*=)\s*({NUM})"),
              ("shadow", rf"\bshadow\([^\n]*?radius:\s*({NUM})|\bshadowRadius\s*=\s*({NUM})")],
    "kt": [("font size", rf"(?<!lineHeight = )(?<!letterSpacing = )(?<![\w.-])({NUM})\.sp\b"), ("shadow", rf"\.shadow\(\s*(?:elevation\s*=\s*)?({NUM})\.dp"),
           ("shadow", rf"\b\w*[eE]levation\s*=\s*({NUM})\.dp")],
    "dart": [("spacing", rf"\b(?:spacing|runSpacing):\s*({NUM})"), ("font size", rf"\bfontSize:\s*({NUM})"), ("radius", rf"\bRadius\.circular\(\s*({NUM})|\bBorderRadius\.circular\(\s*({NUM})|\b[bB]orderRadius:\s*\.circular\(\s*({NUM})"),
             ("shadow", rf"\belevation:\s*({NUM})|\bblurRadius:\s*({NUM})")],
    "xml": [("spacing", rf"(?:margin|padding)\w*=\"({NUM})di?p\""), ("font size", rf"textSize=\"({NUM})[sd]i?p\""),
            ("radius", rf"[rR]adius\w*=\"({NUM})di?p\""), ("shadow", rf"elevation=\"({NUM})di?p\"")],
    "ts": [("spacing", rf"\b(?:padding|margin)\w*['\"]?\s*[:=]\s*\{{?\s*({NUM})\b"), ("spacing", rf"\b(?:gap|rowGap|columnGap)['\"]?\s*[:=]\s*\{{?\s*({NUM})\b"),
           ("spacing", rf"\b(?:[pm][trblxyse]?|gap(?:-[xy])?)-\[({NUM})px\]"),
           ("font size", rf"\bfontSize['\"]?\s*[:=]\s*\{{?\s*({NUM})\b|\btext-\[({NUM})px\]"),
           ("radius", rf"\bborder\w*Radius['\"]?\s*[:=]\s*\{{?\s*({NUM})\b|\brounded(?:-\w+)?-\[({NUM})px\]"),
           ("shadow", rf"\b(?:shadowRadius|elevation)['\"]?\s*:\s*({NUM})\b")],
}
# Calls whose arguments hold the numbers: (category, call, number pattern, skip if argument text matches)
CALLS = {
    "swift": [("spacing", r"\bEdgeInsets\(", rf":\s*({NUM})", None)],
    "kt": [("spacing", r"\b(?:padding|PaddingValues|spacedBy)\(", rf"({NUM})\.dp", None),
           ("spacing", r"\bSpacer\(", rf"({NUM})\.dp", None),
           ("radius", r"\bRoundedCornerShape\(", rf"({NUM})\.dp", None)],
    "dart": [("spacing", r"\bEdgeInsets(?:Directional)?\.\w+\(", rf"(?<![\w.])(?<![*/])(?<![*/] )({NUM})(?![\w.])(?!\s*[*/])", None),
             ("spacing", r"\bSizedBox\(", rf"(?:height|width):\s*({NUM})", r"\bchild\b"),
             ("spacing", r"\bGap\(", rf"({NUM})", None), ("spacing", r"\b(?:padding|margin):\s*\.\w+\(", rf"(?<![\w.])(?<![*/])(?<![*/] )({NUM})(?![\w.])(?!\s*[*/])", None)],
}


def nested(open_, close, other, depth=6):
    """A regex for text without `other`, except inside balanced brackets up to `depth` deep."""
    inner = f"[^{open_}{close}]"
    for _ in range(depth):
        inner = f"(?:[^{open_}{close}]|\\{open_}{inner}*\\{close})"
    return f"(?:[^{open_}{close}{other}]|\\{open_}{inner}*\\{close})*"


ARGS, PROPS = nested("(", ")", ""), nested("{", "}", "<>")
DEAD = "handler does nothing: wire the control up or remove it"
SIX_DIGITS = (r"\bColor\(\s*0x[0-9a-fA-F]{6}\s*\)", "six-digit colour: alpha is 0, so it is invisible. Write 0xFF first")
# High-confidence flags. Kept short on purpose: anything needing judgement belongs in the checklist.
FLAGS = {
    "swift": [(r"\bNavigationView\b", "NavigationView is deprecated: NavigationStack or NavigationSplitView"),
              (r"\.actionSheet\(|\bActionSheet\(", "ActionSheet is deprecated: confirmationDialog"),
              (r"\.(?:foregroundColor|cornerRadius|accentColor|tabItem|navigationBarItems|navigationBarTitle|edgesIgnoringSafeArea)\b(?=\s*[({])|\.navigationBar(?:Leading|Trailing)\b",
               "old SwiftUI API {}: see the table in ios.md, and check the deployment target"),
              (r"\.dynamicTypeSize\(\s*\.\w+\s*\)", "text size pinned: Dynamic Type is switched off here"),
              (r"\.dynamicTypeSize\([^()]*\.\.(?:[.<]\s*(?:DynamicTypeSize)?\.(?!accessibility)\w+|<\s*(?:DynamicTypeSize)?\.accessibility1\b)", "text size capped below the accessibility sizes"),
              (r"\bButton\([^\n{}]*\)\s*\{\s*\}", DEAD)],
    "kt": [(r"^import androidx\.compose\.material\.(?!icons|ripple|pullrefresh|navigation)[\w.*]+", "Material 2 import: check whether this screen mixes Material 2 and 3"),
           (r"\bScaffold\([^{}]*(?:\{[^{}]*(?:\{[^{}]*(?:\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}[^{}]*)*\}[^{}]*)*\}[^{}]*)*\)\s*\{\s*(?P<at>_)\s*->", "Scaffold inner padding ignored: check that nothing sits under the bars"),
           SIX_DIGITS, (r"\bon(?:Click|CheckedChange|ValueChange)\s*=\s*\{\s*(?:\w+\s*->)?\s*\}", DEAD)],
    "dart": [SIX_DIGITS, (r"\bon[A-Z]\w*:\s*\([^()]*\)\s*\{\s*\}", DEAD),
             (rf"\bRichText\((?!{ARGS}textScaler)", "RichText ignores the text size setting: Text.rich, or pass textScaler"),
             (r"TextScaler\.noScaling|textScaleFactor:\s*1(?:\.0+)?(?![\d.])", "text scaling switched off"),
             (r"\bWillPopScope\b", "WillPopScope is deprecated and blocks predictive back: PopScope"),
             (r"useMaterial3:\s*false", "Material 2 theme"),
             (r"\bBottomNavigationBar\(", "BottomNavigationBar is the Material 2 widget: NavigationBar"),
             (r"\bcolorScheme\.(?:surfaceVariant|background|onBackground)\b", "deprecated ColorScheme role: surfaceContainerHighest, surface or onSurface")],
    "ts": [(r"allowFontScaling=\{\s*false\s*\}|allowFontScaling:\s*false|maxFontSizeMultiplier=\{\s*1(?:\.0)?\s*\}", "text scaling switched off"),
           (r"import\s*(?:type\s*)?\{[^}]*\bSafeAreaView\b[^}]*\}\s*from\s*['\"]react-native['\"]", "SafeAreaView from react-native is deprecated and does nothing on Android: react-native-safe-area-context"),
           (r"\bon[A-Z]\w*=\{\s*\([^()]*\)\s*=>\s*\{\s*\}\s*\}", DEAD),
           (rf"<Modal\b(?!{PROPS}onRequestClose(?!=\{{\s*(?:undefined|null)))(?:{PROPS})>", "Modal without onRequestClose: the Android back button cannot close it")],
}


def clean(text, lang):
    """Blank out comments and previews, keeping offsets so line numbers stay right."""
    blank = lambda s: re.sub(r"[^\n]", " ", s)
    if lang == "xml":
        return re.sub(r"<!--.*?-->", lambda m: blank(m[0]), text, flags=re.S)
    token = r'"""[\s\S]*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|//[^\n]*|/\*[\s\S]*?\*/'
    text = re.sub(token, lambda m: blank(m[0]) if m[0][:2] in ("//", "/*") else m[0], text)
    marker = {"swift": r"#Preview\b|:\s*PreviewProvider\b", "kt": r"@\w*Preview\w*\b"}.get(lang)
    if marker:
        # Same length, so brackets inside strings cannot throw off the matching.
        bare, pos = re.sub(token, lambda m: blank(m[0]), text), 0
        while m := re.compile(marker).search(bare, pos):
            start = bare.find("{", m.end())
            if lang == "kt":
                head = re.compile(r"\b(?:(fun)|class|object)\b").search(bare, m.end())
                if not head or not head[1] or (args := bare.find("(", head.end())) < 0:
                    pos = m.end()
                    continue
                after = matching(bare, args)
                if body := re.match(r"\s*(?::\s*\w+\s*)?=\s*", bare[after:]):
                    # An expression body: up to its closing brace, or its own line.
                    after += body.end()
                    line_end = bare.find("\n", after) if "\n" in bare[after:] else len(bare)
                    brace = bare.find("{", after, line_end)
                    end = matching(bare, brace) if brace >= 0 else line_end
                    text, pos = text[:m.start()] + blank(text[m.start():end]) + text[end:], end
                    continue
                start = bare.find("{", after)
            pos = matching(bare, start) if start >= 0 else len(text)
            text = text[:m.start()] + blank(text[m.start():pos]) + text[pos:]
    return text


def matching(text, start, limit=None):
    """Index just past the bracket closing text[start], or the end when it never closes."""
    opener = text[start]
    closer = {"(": ")", "{": "}"}[opener]
    depth = 0
    end = min(len(text), start + limit) if limit else len(text)
    for i in range(start, end):
        depth += (text[i] == opener) - (text[i] == closer)
        if depth == 0:
            return i + 1
    return end


def rgba(raw):
    """(r, g, b, a) in 0..255 / 0..1, or None when the notation is not one we read."""
    if m := re.search(r"0x([0-9a-fA-F_]+)", raw):
        h = m[1].replace("_", "")
        h = h.rjust(8, "F") if len(h) <= 6 else h.rjust(8, "0")
        return tuple(int(h[i:i + 2], 16) for i in (2, 4, 6)) + (int(h[:2], 16) / 255,)
    if m := re.search(r"#([0-9a-fA-F]{3,8})\b", raw):
        h = m[1]
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        if len(h) not in (6, 8):
            return None
        alpha = int(h[6:], 16) / 255 if len(h) == 8 else 1.0
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)
    if re.search(r"white\b", raw, re.I) and not re.search(r"\d", raw):
        return (255, 255, 255, 1.0)
    if re.search(r"black\b", raw, re.I) and not re.search(r"\d", raw):
        return (0, 0, 0, 1.0)
    if raw.startswith(("hsl", "#colorLiteral")) or re.search(r"\b(?:hue|white)\s*:|0x|/", raw):
        return None
    n = [float(x) for x in re.findall(r"(?<![\w.])\d*\.?\d+", raw)]
    if len(n) not in (3, 4) or (raw.startswith("Color.from") and len(n) != 4):  # a variable is one of the arguments
        return None
    if raw.startswith("Color.fromARGB"):
        return tuple(round(x) for x in n[1:]) + (n[0] / 255,)
    unit = 255 if re.search(r"\b(?:red|green)\s*[:=]", raw) and max(n[:3]) <= 1 else 1
    return tuple(round(x * unit) for x in n[:3]) + (n[3] if len(n) == 4 else 1.0,)


def oklab(color):
    lin = [(c / 255 / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4) for c in color[:3]]
    rows = ((0.4122214708, 0.5363325363, 0.0514459929), (0.2119034982, 0.6806995451, 0.1073969566),
            (0.0883024619, 0.2817188376, 0.6299787005))
    l, m, s = (sum(a * b for a, b in zip(r, lin)) ** (1 / 3) for r in rows)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def show(color):
    return "#%02X%02X%02X" % color[:3] + ("" if color[3] >= 0.995 else " %d%%" % round(color[3] * 100))


def argb(raw):
    """Android XML writes alpha first, in the long and the short form."""
    if re.fullmatch(r"#[0-9a-fA-F]{4}", raw):
        raw = "#" + "".join(c * 2 for c in raw[1:])
    return "0x" + raw[1:] if re.fullmatch(r"#[0-9a-fA-F]{8}", raw) else raw


def color_hits(text, lang):
    for m in re.finditer(COLOR[lang], text):
        raw = re.sub(r"\s+", " ", m[0])
        if lang == "xml":
            raw = argb(raw)
        elif lang in ("kt", "dart"):
            raw = re.sub(r"0x([0-9a-fA-F]{6})\b", r"0x00\1", raw)
        yield m.start(), raw


def value_hits(text, lang):
    for category, pattern in VALUES[lang]:
        for m in re.finditer(pattern, text):
            yield category, m.start(), next(g for g in m.groups() if g)
    for category, call, number, skip in CALLS.get(lang, ()):
        for m in re.finditer(call, text):
            args = text[m.end():matching(text, m.end() - 1, 2000) - 1]
            if skip and re.search(skip, args):
                continue
            for n in re.finditer(number, args):
                yield category, m.end() + n.start(), n[1]


def is_token_file(path, root):
    parts = [p.lower() for p in path.relative_to(root).parts[:-1]]
    return path.suffix in LANG and bool(TOKEN_STEM.search(path.stem) or TOKEN_DIR & set(parts)) and (path.suffix != ".xml" or "values" in parts)


def files_under(path):
    if path.is_file():
        yield path
        return
    for child in sorted(path.iterdir()):
        if child.is_symlink():
            continue
        if child.is_dir():
            if child.name.lower() not in SKIP_DIRS and (not child.name.startswith(".")):
                yield from files_under(child)
        else:
            yield child


def scannable(path):
    if path.suffix not in LANG or SKIP_FILE.search(path.name):
        return False
    # Drawables are assets; only layouts are UI code.
    return path.suffix != ".xml" or path.parent.name.startswith("layout")


def read(path):
    return path.read_text(encoding="utf-8", errors="replace")


GROUPS = (("radius", r"radi|corner|shape|round"), ("font size", r"font|typo|text|type"), ("spacing", r"spac|pad|gap|margin|inset|dimen"))


def read_tokens(files, root):
    colors, numbers, sources = [], defaultdict(dict), []
    for path in files:
        if path.name == "Contents.json" and path.parent.suffix == ".colorset":
            try:
                variants = json.loads(read(path))["colors"]
            except (ValueError, KeyError, TypeError):
                continue
            for variant in variants:
                try:
                    parts = variant["color"]["components"]
                    rgb = tuple(int(v, 16) if v.startswith("0x") else round(float(v) * (255 if "." in v else 1))
                                for v in (parts["red"], parts["green"], parts["blue"]))
                    colors.append((path.parent.stem, rgb + (float(parts.get("alpha", 1)),), "swift"))
                except (ValueError, KeyError, TypeError):
                    pass  # a colour that points at a system colour has no components
            continue
        if not is_token_file(path, root) or SKIP_FILE.search(path.name):
            continue
        lang = LANG[path.suffix]
        text = clean(read(path), lang)
        # A component in a theme folder is UI code too: read its tokens, and still check it.
        if TOKEN_STEM.search(path.stem) or not COMPONENT.search(text):
            sources.append(path)
        if lang == "xml":
            for name, value in re.findall(r'<color name="(\w+)">\s*(#\w+)', text):
                if c := rgba(argb(value)):
                    colors.append(("@color/" + name, c, "kt"))
            for name, value, unit in re.findall(rf'<dimen name="(\w+)">\s*({NUM})(dp|dip|sp)', text):
                category = "font size" if unit == "sp" else next((c for c, p in GROUPS if c != "font size" and re.search(p, name, re.I)), "spacing")
                numbers[lang, category].setdefault(float(value), "@dimen/" + name)
            continue
        for pos, raw in color_hits(text, lang):
            line = text[text.rfind("\n", 0, pos) + 1:pos]
            names = re.findall(r"([A-Za-z_]\w*)['\"]?\s*(?::\s*[\w.]+\s*)?[:=]\s*(?:const\s+)?['\"]?$", line)
            if names and (c := rgba(raw)):
                colors.append((names[-1], c, lang))
        for pos, size in ((p, n) for c, p, n in value_hits(text, lang) if c == "font size"):
            if style := re.findall(r"\b(\w+)\s*(?:=>|[:=])\s*[\w.]*\($", text[:text.rfind("(", 0, pos) + 1]):
                numbers[lang, "font size"].setdefault(float(size), style[-1])
        for m in re.finditer(rf"\b([A-Za-z_]\w*)['\"]?\s*(?::\s*\w+\s*)?{':' if lang == 'ts' else '='}\s*({NUM})(?:\.dp|\.sp)?\s*(?=[,;}}\n])", text):
            if float(m[2]) <= 1 or re.search(r"letter|line|tracking", m[1], re.I):
                continue
            owners = re.findall(r"\b(?:enum|object|class|struct|extension|const|let|val)\s+([A-Za-z]\w*)", text[:m.start()])
            owner = next((o for o in reversed(owners) if o != m[1] and o[0].isupper() or re.search(rf"\b{o}\s*(?::[^=]*)?=\s*\{{", text)), "")
            for category, pattern in GROUPS:
                if re.search(pattern, m[1], re.I) or (not any(re.search(p, m[1], re.I) for _, p in GROUPS) and re.search(pattern, owner, re.I)):
                    numbers[lang, category].setdefault(float(m[2]), f"{owner}.{m[1]}".strip("."))
                    break
    return colors, numbers, sources


def project_root(paths):
    """The repository, else the nearest folder with a build file, else None."""
    for markers in ((".git",), ("package.json", "pubspec.yaml", "settings.gradle", "settings.gradle.kts", "Package.swift", "*.xcodeproj")):
        for path in paths:
            for parent in (path, *path.parents):
                if parent.is_dir() and any(next(parent.glob(m), None) for m in markers):
                    return parent
    return None


def main():
    parser = argparse.ArgumentParser(description="List hardcoded design values and UI flags in mobile code.")
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--limit", type=int, default=15, help="values listed per category (default 15, 0 for all)")
    parser.add_argument("--tokens", type=Path, help="folder of a theme package that lives outside the project")
    args = parser.parse_args()
    missing = [p for p in args.paths if not p.exists()]
    for p in missing:
        print(f"skipped, not found: {p}", file=sys.stderr)
    paths = [p.resolve() for p in args.paths if p.exists()]
    if not paths:
        sys.exit("nothing to scan")
    root = project_root(paths)
    if not root:
        root = paths[0] if paths[0].is_dir() else paths[0].parent
        if not args.tokens:
            print(f"No project folder recognised, so tokens were only looked for in {root}. If the theme is elsewhere, add --tokens FOLDER.")
    colors, numbers, sources = read_tokens(files_under(root), root)
    if args.tokens:
        if not args.tokens.is_dir():
            sys.exit(f"--tokens is not a folder: {args.tokens}")
        extra = args.tokens.resolve()
        more_colors, more_numbers, more_sources = read_tokens(files_under(extra), extra.parent)
        # The app's own tokens win, both for a value and for a name both sides use.
        # shortcut: when the app has two names for one value, only the first is known here; keep all names if that misleads.
        own = {(name, lang) for name, _, lang in colors}
        colors += [c for c in more_colors if (c[0], c[2]) not in own]
        sources += more_sources
        for category, names in more_numbers.items():
            taken = numbers[category].values()
            numbers[category] = {**{v: n for v, n in names.items() if n not in taken}, **numbers[category]}

    found, flags, count = defaultdict(lambda: defaultdict(list)), defaultdict(list), 0
    seen = set()
    for path in (f for p in paths for f in files_under(p)):
        if path in seen or not scannable(path):
            continue
        seen.add(path)
        count += path not in sources
        lang = LANG[path.suffix]
        text = clean(read(path), lang)
        lines = [m.start() for m in re.finditer("\n", text)]
        where = lambda pos: f"{path.relative_to(root) if path.is_relative_to(root) else path}:{bisect(lines, pos - 1) + 1}"
        # Token files hold values on purpose, but a flag there is as wrong as anywhere.
        for pos, raw in () if path in sources else color_hits(text, lang):
            c = rgba(raw)
            found["color"][show(c) if c else raw, "kt" if lang == "xml" else lang].append((where(pos), c, "kt" if lang == "xml" else lang))
        for category, pos, number in () if path in sources else value_hits(text, lang):
            if abs(float(number)) > 1:
                found[category][abs(float(number)), lang].append((where(pos), None, lang))
        for pattern, message in FLAGS.get(lang, ()):
            for m in re.finditer(pattern, text, re.M):
                flags[message.replace("{}", m[0].strip("."))].append(where(m.start("at") if "at" in m.groupdict() else m.start()))

    limit = args.limit or None
    every = [w for places in flags.values() for w in places] + [p[0] for v in found.values() for ps in v.values() for p in ps]
    # Places outside the project are absolute; a mix has no common folder.
    folder = os.path.commonpath([os.path.dirname(w) for w in every]) if len({os.path.isabs(w) for w in every}) == 1 else ""
    cut = len(folder) + 1 if folder else 0
    print(f"Scanned {count} files. Token files, read but not checked: " + (", ".join(str(s.relative_to(root) if s.is_relative_to(root) else s) for s in sources[:5]) or "none found")
          + (f" and {len(sources) - 5} more" if len(sources) > 5 else ""))
    print("Candidates, not violations: judge each one in context." + (f" Paths are under {folder}/" if folder else "") + "\n")
    if flags:
        print("FLAGS")
        for message, places in sorted(flags.items(), key=lambda kv: -len(kv[1])):
            print(f"  {message}  x{len(places)}\n      {places_text(places, cut)}")
        print()
    for category in ("color", "spacing", "font size", "radius", "shadow"):
        values = found.get(category)
        if not values:
            continue
        print(f"{category.upper()}: {sum(map(len, values.values()))} uses, {len(values)} distinct")
        langs = sorted({lang for _, lang in values})
        if category == "color" and colors:
            named = list(dict.fromkeys(f"{n} {show(c)}" for n, c, _ in colors))
            print("  tokens: " + ", ".join(named[:12]) + (f" and {len(named) - 12} more" if len(named) > 12 else ""))
        if category in ("spacing", "font size", "radius"):
            for lang in langs:
                known = numbers[lang, category]
                print("  tokens" + (f" ({lang})" if len(langs) > 1 else "") + ": " + (", ".join(f"{n:g}" for n in sorted(known)) or "no scale found"))
        ranked = sorted(values.items(), key=lambda kv: -len(kv[1]))
        for (value, lang), places in ranked[:limit]:
            if category == "color":
                label, note = value, color_note(places[0], colors)
            else:
                label = f"{value:g}"
                known = numbers[lang, category]
                # One or two stray constants are not a scale, so don't call anything off it.
                note = f"  = {known[value]}" if value in known else "  off the scale" if len(known) > 2 else ""
            print(f"  {label}  x{len(places)}{note}\n      {places_text([p[0] for p in places], cut)}")
        if limit and len(ranked) > limit:
            print(f"  ... {len(ranked) - limit} more values (--limit 0 shows all)")
        print()


def places_text(places, cut):
    places = [p[cut:] for p in dict.fromkeys(places)]
    return ", ".join(places[:4]) + (f" and {len(places) - 4} more" if len(places) > 4 else "")


def color_note(place, tokens):
    _, color, lang = place
    tokens = [t for t in tokens if t[2] == lang]
    if not color or not tokens:
        return ""
    lab = oklab(color)
    name, token, _ = min(tokens, key=lambda t: (sum((a - b) ** 2 for a, b in zip(oklab(t[1]), lab)), abs(t[1][3] - color[3])))
    distance = sum((a - b) ** 2 for a, b in zip(oklab(token), lab)) ** 0.5
    # SwiftUI's 0..1 colours can land one step off after rounding; hex cannot.
    if color[:3] == token[:3] or lang == "swift" and distance < 0.002:
        same = list(dict.fromkeys(t[0] for t in tokens if t[1] == token))
        name = " or ".join(same[:4]) + (f" and {len(same) - 4} more" if len(same) > 4 else "")
        return f"  = {name}" + ("" if abs(token[3] - color[3]) < 0.01 else " with different opacity")
    # shortcut: 0.03 is a judgement call, not a published threshold; tune it if near matches get noisy
    return f"  close to {name} {show(token)}" if distance < 0.03 else ""


if __name__ == "__main__":
    main()
