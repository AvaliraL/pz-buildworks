"""Syntax check (lupa / Lua 5.4 parser) + scan for constructs Kahlua lacks, for each Lua file given.
Usage: python _lua_check.py file.lua [more.lua ...]   Exit code 1 if any file fails."""
import re, sys
import lupa

L = lupa.LuaRuntime()
compile_ = L.eval("function(s) local f, e = load(s) return e end")
BAD = [("next(", "next()"), ("goto ", "goto"), ("//", "integer division"), (" & ", "bitwise &"),
       (" | ", "bitwise |"), ("<<", "shift"), (">>", "shift"), ("debug.", "debug library")]
failed = False
for p in sys.argv[1:]:
    src = open(p, encoding="utf-8").read()
    err = compile_(src)
    code = re.sub(r"--\[\[.*?\]\]", "", src, flags=re.S)
    code = re.sub(r"--[^\n]*", "", code)
    code = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', '""', code)
    bad = sorted({label for tok, label in BAD if tok in code})
    ok = not err and not bad
    failed |= not ok
    print("%s  %s  syntax: %s  non-Kahlua: %s" % ("OK  " if ok else "FAIL", p.split("\\")[-1], err or "ok", bad or "none"))
sys.exit(1 if failed else 0)
