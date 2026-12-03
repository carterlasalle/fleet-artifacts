import re, sys, hashlib
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8").read()
orig_sha = hashlib.sha256(s.encode()).hexdigest()

css_anchor = "  table { width:100%; border-collapse:collapse; margin:12px 0 8px; font-size:13.5px; }"
assert s.count(css_anchor) == 1, "css anchor not unique"
s = s.replace(css_anchor, css_anchor + """
  /* deployer 2026-12-03: keep wide tables inside their own scroll box so the
     document never scrolls sideways at phone width. */
  .tscroll { max-width:100%; overflow-x:auto; -webkit-overflow-scrolling:touch;
             border:1px solid var(--line,#232a33); border-radius:8px; margin:12px 0 10px;
             scrollbar-width:thin; scrollbar-color:var(--faint,#5b6673) transparent; }
  .tscroll table { margin:0; border:0; width:auto; min-width:100%; }
  .tscroll th { white-space:nowrap; }
  .tscroll td, .tscroll th { overflow-wrap:normal; }
  .tscroll::-webkit-scrollbar { height:9px; }
  .tscroll::-webkit-scrollbar-track { background:transparent; }
  .tscroll::-webkit-scrollbar-thumb { background:var(--edge,#1e242c); border-radius:5px; }""")

n_before = s.count("<table")
s, n = re.subn(r"<table>(.*?)</table>", r'<div class="tscroll"><table>\1</table></div>', s, flags=re.S)
assert n == n_before == 4, f"wrapped {n} of {n_before}"

open(dst, "w", encoding="utf-8").write(s)
print("source_sha256", orig_sha)
print("fixed_sha256 ", hashlib.sha256(s.encode()).hexdigest())
print("tables_wrapped", n, "bytes", len(s.encode()))
