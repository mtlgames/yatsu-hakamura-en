-- Debug warp: redirect the first scene change after a cold boot to any scene.
--   python -X utf8 tools/skill.py emu.py ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='data_select'"
--     --frames 900
-- SCENE: a name in IDS below (Param/SceneList.prm), or a script file sSS_CC_PP (any Scenario/*.mtb).
-- scene_states.py also passes SCENE_FLAG/SCENE_VAL; the flag is ignored here, the proof is the game itself
-- loading the scene's SceneInfo layout (or, for a script, opening that file).

local CHANGE_SCENE = 0x20297b4 -- changeScene(obj, u16 id, flag)
local LOAD_LAYOUT = 0x20277b0  -- loadSceneInfo(obj, const char *name): /SceneInfo/<name>.narc
local IDS = {
  title_01 = 0, title_02 = 1, title_03 = 2, title_04 = 3, movie1 = 4, movie2 = 5, movie3 = 6,
  data_select = 10, name_input = 11, name_input2 = 12, outline = 20, menu_01 = 100, menu_02 = 101,
  keyword_List = 102, news_List = 105, game_List = 106, soukan_01 = 110, event_List = 116, setting_01 = 120,
  tutorial = 150, skip = 160, game_00 = 200, game_01 = 201, game_02 = 202, game_03 = 203, game_11 = 211,
  minigameselect = 299, save_dialog = 300, save_error = 310, confirm_dialog = 320, cave_01 = 400, trial = 500,
  end_save = 600, scenario = 50000, scenarioselect = 50001, newspaper = 50010, news_select = 50011,
  dungeon = 50020, movie = 50030, tutorial_base = 50040, DebugMenu = 50090, nametest = 997, test = 999,
}

-- Screens opened from inside another: warp there, then touch (bottom-screen coordinates) once it has settled.
-- { scene to warp to, touch, layout that proves it opened }
local TAPS = {
  save_from_story = { "s01_00_00", "t152,180", "save_dialog" },
  log_from_story = { "s01_00_00", "t192,180" },
  menu_from_story = { "s01_00_00", "t235,180" },
  puzzle_from_list = { "game_List", "t70,14" },
}

local name = SCENE ~= "" and SCENE or nil
local tap = TAPS[name]
local base = tap and tap[1] or name
local chapter, section, part = tostring(base):match("^s(%d+)_(%d+)_(%d+)$")
local target = chapter and IDS.scenario or IDS[base]
if name and not target then error("warp.lua: no scene " .. name) end
local tapped = false
local warped = target == nil
local reached = false
local last

local function proven(n)
  if warped and not reached then
    reached = true
    L.log("SCENE_OK " .. name .. " frame " .. n)
  end
end

L.on_exec(CHANGE_SCENE, function()
  local id = memory.getregister("arm9.r1")
  if not warped then
    memory.setregister("arm9.r1", target)
    memory.setregister("arm9.r2", 0)
    warped = true
    L.log("SCENE_FAIL " .. name .. " (not loaded yet)")
    L.log("WARP " .. id .. " -> " .. target .. " frame " .. L.frame)
  else
    L.log("CHANGE " .. id .. " frame " .. L.frame)
  end
end)

L.on_exec(LOAD_LAYOUT, function()
  local a, s = memory.getregister("arm9.r1"), ""
  while memory.readbyte(a) ~= 0 and #s < 40 do s = s .. string.char(memory.readbyte(a)); a = a + 1 end
  L.log("LOAD " .. s .. " frame " .. L.frame)
  if tap then
    if tapped and (not tap[3] or s == tap[3]) then proven(L.frame) end
  elseif not chapter and s == name then
    proven(L.frame)
  end
end)

if tap then
  L.on_frame(function(n)
    if warped and not tapped and n >= 900 then
      L.press(tap[2], 6)
      tapped = true
      L.log("TAP " .. tap[2] .. " frame " .. n)
      if not tap[3] then L.log("SCENE_OK " .. name .. " frame " .. n) end -- no layout to wait for: the proof shot is the check
    end
  end)
end

-- A script name swaps the file the scenario scene opens (Scenario/sSS/sSS_CC_PP.mtb).
-- (an exec hook on the call site itself never fired, so hook sprintf and filter on the return address)
local SPRINTF, MTB_RETURN = 0x2020500, 0x205aef0
local swapped = false
L.on_exec(SPRINTF, function()
  if memory.getregister("arm9.r14") ~= MTB_RETURN then return end
  local sp = memory.getregister("arm9.r13")
  if chapter and not swapped then
    memory.setregister("arm9.r2", tonumber(chapter))
    memory.setregister("arm9.r3", tonumber(chapter))
    memory.writedword(sp, tonumber(section))
    memory.writedword(sp + 4, tonumber(part))
    swapped = true
  end
  local loaded = string.format("s%02d_%02d_%02d", memory.getregister("arm9.r2"), memory.readdword(sp),
    memory.readdword(sp + 4))
  L.log("MTB " .. loaded .. " frame " .. L.frame)
  if not tap and loaded == name then proven(L.frame) end
end)
