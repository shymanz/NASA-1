"""Render a Markdown file with $-math to PDF via headless Chrome (marked + KaTeX from CDN)."""
import json, subprocess, sys

src, out_html, out_pdf = sys.argv[1:4]
md = open(src, encoding="utf-8").read()
html = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>The Inverse Theory</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js"></script>
<style>
@page{size:Letter;margin:2.2cm}
body{font-family:Georgia,'Times New Roman',serif;font-size:11pt;line-height:1.45;color:#111;max-width:46em;margin:auto}
h1{font-size:19pt;text-align:center;line-height:1.25}
h2{font-size:14pt;margin-top:1.6em;border-bottom:1px solid #999}
h3{font-size:12pt}
table{border-collapse:collapse;width:100%;font-size:9.5pt;margin:1em 0}
th,td{border:1px solid #888;padding:4px 6px;vertical-align:top}
th{background:#eee}
hr{border:0;border-top:1px solid #bbb}
.katex-display{overflow-x:auto;overflow-y:hidden}
a{color:#114}
</style></head><body><div id="c"></div>
<script>
const md = """ + json.dumps(md) + """;
const math = [];
let t = md.replace(/\\$\\$([\\s\\S]+?)\\$\\$/g, (m, x) => { math.push([x, true]); return "@@M" + (math.length - 1) + "@@"; })
          .replace(/\\$([^$\\n]+?)\\$/g, (m, x) => { math.push([x, false]); return "@@M" + (math.length - 1) + "@@"; });
let h = marked.parse(t);
h = h.replace(/@@M(\\d+)@@/g, (m, i) => katex.renderToString(math[i][0], {displayMode: math[i][1], throwOnError: false}));
document.getElementById("c").innerHTML = h;
document.title = "done";
</script></body></html>"""
open(out_html, "w", encoding="utf-8").write(html)
chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                "--virtual-time-budget=15000", f"--print-to-pdf={out_pdf}", "file://" + out_html], check=True)
