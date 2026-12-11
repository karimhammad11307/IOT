import markdown, re, shutil

src = open("Submission/Team_Guide.md", encoding="utf-8").read()
src = src.replace("> [!IMPORTANT]\n", "> **IMPORTANT:** ")
src = src.replace("![architecture](architecture.png)", '<img src="arch_small.png">')
body = markdown.markdown(src, extensions=["tables", "fenced_code"])
css = """
@page { size: A4; margin: 1.6cm; }
body { font-family: "Liberation Sans", Arial; font-size: 10pt; }
h1 { font-size: 20pt; color:#1f3d7a; }
h2 { font-size: 14pt; color:#1f3d7a; border-bottom: 1px solid #1f3d7a; margin-top: 14pt; }
h3 { font-size: 11.5pt; color:#2a2a2a; }
table { border-collapse: collapse; width: 100%; }
td, th { border: 1px solid #888; padding: 2pt 4pt; font-size: 8.5pt; vertical-align: top; }
th { background: #dbe6f7; }
code { font-family: "Liberation Mono"; font-size: 8.5pt; }
pre { font-family: "Liberation Mono"; font-size: 8.5pt; background:#f2f2f2; }
blockquote { border-left: 3px solid #c00; margin-left: 4pt; padding-left: 6pt; }
"""
open("build/team_guide.html", "w", encoding="utf-8").write(
    '<html><head><meta charset="utf-8"><style>%s</style></head><body>%s</body></html>' % (css, body))
