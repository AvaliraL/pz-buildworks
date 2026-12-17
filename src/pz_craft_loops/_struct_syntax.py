# Syntax check (Lua 5.x load) of the test-structure Lua files in the test bundle.
import glob, os
import lupa

L = lupa.LuaRuntime()
chk = L.eval("function(s) local f, e = (loadstring or load)(s) return e or 'ok' end")
for p in glob.glob(r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42\media\lua\*\KBWTest_Structure*.lua"):
    print(os.path.basename(p), chk(open(p, encoding="utf-8").read()))
