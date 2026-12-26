-- With warp.lua and SCENE = game_01 / 02 / 03 (9x9, 5x5, 7x7 board): open crossword PUZZLE (CWL_00_NN.dat, CWQ_00_NN.fmg)
-- instead of number 0. tools/debug/puzzles.py runs it. Needs --debugger.
for _, path in ipairs({ 0x203acac, 0x203accc }) do -- (_, number, out) -> "/Minigame/CWL_00_%02d.dat", "CWQ_00_%02d"
  L.on_exec(path, function() memory.setregister("arm9.r1", PUZZLE) end)
end
