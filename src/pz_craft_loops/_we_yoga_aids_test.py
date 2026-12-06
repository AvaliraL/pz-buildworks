"""Run the LS_YogaAids mock test (zomboid/LS_YogaAids/tests/test_yoga_aids.py, real Lifestyle files under lupa,
`next` removed) against the World Essentials version, WorldEssentialsYogaAids.lua (note 83, 2026-11-30), plus
one more case: Lifestyle's files load AFTER ours (World Essentials may load first). Mocks only, not in game."""
import os

SRC = r"c:\Users\josep\Kiro\zomboid\LS_YogaAids\tests\test_yoga_aids.py"
WE_FILE = (r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials (base, our files only)\42\media\lua"
           r"\client\WorldEssentialsYogaAids.lua")
code = open(SRC, encoding="utf-8").read()
code = code.replace('MOD = os.path.join(HERE, "..", "42", "media", "lua", "client", "LS_YogaAids.lua")',
                    "MOD = %r" % WE_FILE)
code = code.replace("LS_YogaAids", "WorldEssentialsYogaAids")
assert "MOD = %r" % WE_FILE in code, "test layout changed: MOD line not found"

late = '''

def scenario_late_lifestyle():
    L = runtime(load_lifestyle=False)
    L.execute(open(YOGA, encoding="utf-8").read())
    L.execute(open(MENU, encoding="utf-8").read())
    L.execute("for _, fn in ipairs(GAMESTART) do fn() end")
    L.execute("resetWorld(); put(0,0,0,'recreational_sports_01_34'); P = newPlayer(0,0,0); A = newAction(P, 2); A:waitToStart()")
    check("Lifestyle loaded after us: wrapped at game start, gym mat counts", L.eval("bonusOf(A) == 3"))
    L.execute("for _, fn in ipairs(GAMESTART) do fn() end")
    L.execute("resetWorld(); put(0,0,0,'recreational_sports_01_34'); P = newPlayer(0,0,0); A = newAction(P, 2); A:waitToStart()")
    check("second game start does not wrap twice (bonus still 3)", L.eval("bonusOf(A) == 3"))
'''
marker = "for fn in (scenario_baseline,"
assert marker in code
code = code.replace(marker, late + "\n" + marker.replace("(scenario_baseline,", "(scenario_late_lifestyle, scenario_baseline,"))
os.chdir(os.path.dirname(SRC))
exec(compile(code, SRC, "exec"), {"__name__": "__main__", "__file__": SRC})
