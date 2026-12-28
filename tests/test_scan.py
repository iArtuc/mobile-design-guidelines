"""Self-check for scan.py. Run: python3 tests/test_scan.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

SCAN = Path(__file__).parent.parent / "mobile-design-guidelines/scripts/scan.py"

FILES = {
    "ios/Theme.swift": "enum Spacing {\n  static let s: CGFloat = 8\n  static let m: CGFloat = 16\n  static let l: CGFloat = 24\n}\n",
    "ios/AccessTokenResponse.swift": "let c = Color(red: 0.5, green: 0.25, blue: 0)\n",  # an auth token, not a design token
    "ios/View.swift": """// Color(hex: "#111111") in a comment
Text("a").padding(16).padding(.top, 13).font(.system(size: 10))
Text("b").foregroundStyle(.red).background(Color.white)
#Preview { Text("p").padding(77) }
Text("c").padding(19).foregroundColor(.red)
""",
    "ios/Assets.xcassets/Brand.colorset/Contents.json":
        '{"colors":[{"color":{"components":{"red":"0x80","green":"0x40","blue":"0x00","alpha":"1.000"}}}]}',
    "android/ui/theme/Color.kt": "val Brand = Color(0xFF3355CC)\nval Link = Color(0xFF3355CC)\n",
    "android/Screen.kt": """import androidx.compose.material.BottomNavigation
import androidx.compose.material.icons.Icons
fun A() { Box(Modifier.padding(horizontal = 21.dp,
    vertical = 22.dp).background(Color(0xFF3355CC)).background(Color.Transparent)) }
fun C() { Scaffold(
  bottomBar = { Bar() }
) { _ -> List() } }
fun B() { Text("https://x.y", color = Color(0x803355CC)) }
""",
    "android/res/layout/row.xml": '<View android:background="#80FF0000" android:layout_marginTop="23dp"/>',
    "android/res/drawable/icon.xml": '<path android:fillColor="#ABCDEF"/>',
    "flutter/app_theme.dart": "const brand = Color(0xFF3355CC);\nfinal t = TextTheme(titleLarge: TextStyle(fontSize: 22), bodyLarge: TextStyle(\n  fontSize: 16), bodySmall: TextStyle(fontSize: 12));\nTextStyle get caption => GoogleFonts.inter(\n  fontSize: 11);\n",
    "flutter/a.dart": "final a = [SizedBox(height: 31), SizedBox(width: 200, child: x), Colors.transparent, Colors.red.shade500,\n"
                      " EdgeInsets.symmetric(horizontal: 33, vertical: 34), TextStyle(fontSize: 16)];\n",
    "flutter/a.g.dart": "final a = Color(0xFF123123);\n",
    "rn/tokens/index.ts": "export const spacing = { s: 8, m: 16, l: 24, letterSpacing: 3 };\n",
    "rn/A.tsx": """const s = { color: '#fff', marginTop: 35, marginLeft: 16, gap: 1, padding: 0, tint: 'transparent' };
<Text allowFontScaling={false} className="p-[36px]" href="#section">x</Text>
<Modal visible={v} onRequestClose={close}><A/></Modal>
<Modal visible={v}><A/></Modal>
""",
    "rn/node_modules/x/B.tsx": "const s = { marginTop: 99 };\n",
    "rn/A.test.tsx": "const s = { marginTop: 98 };\n",
    "misc/k/theme/DangerButton.kt": "@Composable fun DangerButton() { Box(Modifier.padding(41.dp)) }\n",
    "misc/k/A.kt": """@Preview
@Composable fun P() = Screen()
@Composable fun Screen() { Box(Modifier.padding(21.dp)); Text("a", lineHeight = 24.sp, fontSize = 15.sp)
  Button(onClick = { /* todo */ }) { } }
""",
    "misc/d/a.dart": """final a = [Color.fromARGB(255, r, 10, 20), Color.fromRGBO(r, 10, 20, 0.5), Color(0xFFFFFF), Text("x", textScaleFactor: 1.2), BoxDecoration(borderRadius: .circular(13)),
 EdgeInsets.all(base * 9), IconButton(onPressed: () {}, icon: x), RichText(text: y), RichText(text: y, textScaler: z)];
""",
    "misc/x/res/values/dimens.xml": '<resources><dimen name="space_m">16dp</dimen></resources>',
    "misc/x/res/layout/m.xml": '<L android:layout_margin="16dp" android:background="#8F00"/>',
    "misc/r/a.tsx": '<Modal visible={n > 0} onRequestClose={close}/>;<Link to="#abc"/>;<B onPress={() => {}}/>;const s = {margin: 16}',
    "misc/s/A.swift": '#Preview { Text("}").padding(77) }\nText("a").dynamicTypeSize(.small ... .large).padding(18)\nText("b").dynamicTypeSize(...DynamicTypeSize.accessibility3)\nButton("Go") { }\n',
    "misc/s/Theme.swift": "enum Spacing {\n  static let s: CGFloat = 8\n  static let m: CGFloat = 16\n  static let l: CGFloat = 24\n}\n",
    "two/r/theme/AppProvider.tsx": 'export const brand = "#F0F0F0";\nexport const P = () => <Ctx.Provider value={1}/>;\n',
    "two/r/a.tsx": """const s = { color: "#F0F0F0", tint: "#F1F0F0" };
<Modal onShow={() => { if (ready) { log({ a: 1 }); } }} />;
<Modal onRequestClose={undefined}/>;
<Modal onShow={() => { if (ready) { log({ a: 1 }); } }} onRequestClose={close}/>;
""",
    "two/x/res/values/colors.xml": '<resources><color name="surface">#FFFFFF</color><color name="tint">#8123</color></resources>',
    "two/x/res/values-night/colors.xml": '<resources><color name="surface">#000000</color></resources>',
    "two/x/res/layout/m.xml": '<L android:background="#000000" android:tint="#8123"/>',
    "two/k/A.kt": """@Preview
@Composable
fun Demo() =
    MaterialTheme {
        Text("Preview", fontSize = 99.sp)
    }
@Composable fun Real() { Text("x", fontSize = 15.sp) }
""",
    "two/d/a.dart": "final a = RichText(text: TextSpan(children: [TextSpan(style: TextStyle(fontSize: f(16)))]), textScaler: s);\n",
    "two/s/A.swift": 'Text("a").dynamicTypeSize(.small ..< .accessibility1)\n.background(Color(red: 0, green: 0, blue: 0))\n',
    "two/s/A.xcassets/Surface.colorset/Contents.json": '{"colors":[{"color":{"components":{"red":"1.0","green":"1.0","blue":"1.0"}}},'
        '{"appearances":[{"value":"dark"}],"color":{"components":{"red":"0.0","green":"0.0","blue":"0.0"}}}]}',
}


def scan(folder, *args):
    done = subprocess.run([sys.executable, "-I", str(SCAN), str(folder), "--limit", "0", *args], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout.replace(str(folder), "FOLDER")  # a random folder name can hold any number


def check(out, present=(), absent=()):
    for text in present:
        assert text in out, f"missing {text!r} in:\n{out}"
    for text in absent:
        assert text not in out, f"unexpected {text!r} in:\n{out}"


with tempfile.TemporaryDirectory() as tmp:
    for name, text in FILES.items():
        path = Path(tmp, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    ios = scan(Path(tmp, "ios"))
    check(ios, ["tokens: 8, 16, 24", "16  x1  = Spacing.m", "13  x1  off the scale", "19  x1", "\n  10  x1", "#FFFFFF  x1",
                "#804000  x1  = Brand", "View.swift:5", "old SwiftUI API foregroundColor"],
          ["#111111", "77", "checked: AccessToken"])

    android = scan(Path(tmp, "android"))
    check(android, ["Material 2 import", "Screen.kt:1", "Screen.kt:7", "21  x1", "22  x1", "23  x1", "#3355CC  x1  = Brand or Link",
                    "#3355CC 50%  x1  = Brand or Link with different opacity", "#FF0000 50%"], ["Transparent", "#ABCDEF", "Screen.kt:2"])

    flutter = scan(Path(tmp, "flutter"))
    check(flutter, ["tokens: brand #3355CC", "tokens: 11, 12, 16, 22", "16  x1  = bodyLarge", "31  x1", "33  x1", "34  x1", "Colors.red.shade500"], ["200", "transparent", "#123123"])

    rn = scan(Path(tmp, "rn"))
    check(rn, ["text scaling switched off", "without onRequestClose: the Android back button cannot close it  x1", "A.tsx:4",
               "#FFFFFF  x1", "35  x1", "36  x1", "tokens: 8, 16, 24\n"], ["99", "98", "#section", "\n  1  x"])

    # The app's own tokens win over the shared package: by value, and by name.
    for name, text in {
        "mix/app/package.json": "{}",
        "mix/app/theme/tokens.ts": "export const Radius = { small: 6, md: 12 };\nexport const colors = { brand: '#112233' };\n",
        "mix/app/A.tsx": "const s = { borderRadius: 12, a: { borderRadius: 16 }, b: { borderRadius: 24 }, color: '#445566', c: { color: '#112233' } };\n",
        "mix/shared/tokens.ts": "export const Radius = { md: 16, other: 12, big: 24 };\nexport const colors = { brand: '#445566' };\n",
    }.items():
        Path(tmp, name).parent.mkdir(parents=True, exist_ok=True)
        Path(tmp, name).write_text(text)
    check(scan(Path(tmp, "mix/app"), "--tokens", str(Path(tmp, "mix/shared"))),
          ["12  x1  = Radius.md", "24  x1  = Radius.big", "#112233  x1  = brand"],
          ["16  x1  = ", "Radius.other", "#445566  x1  = brand"])

    screen = Path(tmp, "rn/screens/B.tsx")
    screen.parent.mkdir()
    screen.write_text("const s = { marginTop: 35 };\n")
    one = scan(screen)
    check(one, ["Scanned 1 files", "No project folder recognised", "none found"])
    check(scan(screen, "--tokens", str(Path(tmp, "rn/tokens"))), ["tokens: 8, 16, 24", "rn/tokens/index.ts"], ["No project folder"])
    Path(tmp, "rn/package.json").write_text("{}")
    check(scan(screen), ["Scanned 1 files", "tokens: 8, 16, 24"], ["No project folder"])

    misc = Path(tmp, "misc")
    kt = scan(misc / "k")
    check(kt, ["21  x1", "A.kt:3", "41  x1", "15  x1", "remove it  x1", "A.kt:4"], ["\n  24  x"])
    check(scan(misc / "d"), ["#FFFFFF 0%", "alpha is 0", "13  x1", "remove it  x1", "RichText ignores the text size setting: Text.rich, or pass textScaler  x1"], ["scaling switched off", "\n  9  x", "#0A14"])
    check(scan(misc / "x"), ["= @dimen/space_m", "#FF0000 53%"])
    check(scan(misc / "r"), ["remove it  x1"], ["onRequestClose", "#AABBCC"])
    check(scan(misc / "s"), ["18  x1  off the scale", "capped below the accessibility sizes  x1", "remove it  x1"], ["77"])
    # Together: a Swift token is never suggested for TypeScript or XML.
    both = scan(misc)
    check(both, ["= @dimen/space_m"], ["Spacing.m\n"])
    # Two folders outside any project used to crash.
    two = subprocess.run([sys.executable, "-I", str(SCAN), str(misc / "r/a.tsx"), str(misc / "k/A.kt")], capture_output=True, text=True)
    assert two.returncode == 0 and "a.tsx:1" in two.stdout and "A.kt:3" in two.stdout, two.stderr + two.stdout

    two = Path(tmp, "two")
    check(scan(two / "r"), ["= brand", "close to brand", "cannot close it  x2", "a.tsx:2, a.tsx:3"])
    check(scan(two / "x"), ["#000000  x1\n", "#112233 53%  x1  = @color/tint\n"])
    check(scan(two / "k"), ["15  x1", "A.kt:7"], ["99"])
    check(scan(two / "d"), [], ["RichText"])
    check(scan(two / "s"), ["capped below the accessibility sizes  x1", "#000000  x1  = Surface"])

print("scan.py: all checks passed")
