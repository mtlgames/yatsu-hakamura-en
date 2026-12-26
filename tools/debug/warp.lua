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
  keyword_List = 102, news_List = 105, game_List = 106, sums_List = 107, soukan_01 = 110, event_List = 116, setting_01 = 120,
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

-- "s01_00_00~data_select": the first scene as usual, then 設定 (settings) in its menu opens the second one instead
-- (save in the story, then look at the save slot).
-- "data_select~data_select~s05_01_00": the story that starts in between is that script (so its chapter is saved).
local first, second = SCENE:match("^(.-)~(.+)$")
local story
if second and second:find("~") then second, story = second:match("^(.-)~(.+)$") end
local name = SCENE ~= "" and (first or SCENE) or nil
local unlock = name and name:sub(-1) == "+" -- "keyword_List+": every quote, newspaper, puzzle... counts as found
local half = name and name:sub(-1) == "%" -- "news_List%": every other one, to see how a missing one looks
local plain = name and name:gsub("[+%%]$", "")
local tap = TAPS[plain]
local base = tap and tap[1] or plain
local chapter, section, part = tostring(base):match("^s(%d+)_(%d+)_(%d+)$")
local paper, page = tostring(base):match("^news_(%d+)_(%d+)$") -- a newspaper, by its Msg/News file
local record = tostring(base):match("^outline_(%d+)$") -- "the story so far", by its record number in OutlineData.olb
if record then
  base = "outline"
  L.on_exec(0x204ab0c, function() memory.setregister("arm9.r1", tonumber(record)) end)
end
local film = tostring(base):match("^movie(%d)$") -- 1 = opening, 2 = ending: the number the movie scene plays
local start = chapter
if story then chapter, section, part = story:match("^s(%d+)_(%d+)_(%d+)$") end
-- FROM: lines.lua plays the tutorials (chapter 91) as plain story
local target = start and (start == "91" and not FROM and IDS.tutorial_base or IDS.scenario) or paper and IDS.newspaper or film and IDS.movie or IDS[base]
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
    L.log("FLAG " .. memory.getregister("arm9.r2"))
    memory.setregister("arm9.r2", 0)
    if film then memory.writebyte(memory.readdword(0x20b7ae4) + 0x11, tonumber(film)) end
    warped = true
    -- the save data's "is this one found/read" tests, turned into `return 1`
    for _, test in ipairs((unlock or half) and { 0x2019940, 0x2019970, 0x20199a0, 0x20199d0, 0x2019a44, 0x2019a74, 0x2019aa4, 0x2019ad8 } or {}) do
      memory.writedword(test, unlock and 0xe3a00001 or 0xe2010001) -- mov r0, #1 / and r0, r1, #1
      memory.writedword(test + 4, 0xe12fff1e)
    end
    if unlock then -- the newspaper and quote lists' own test of flag (1, 0): show the totals
      memory.writedword(0x2031dd4, 0xe3a05001) -- mov r5, #1
      memory.writedword(0x207e2ec, 0xe3b04001) -- movs r4, #1
    end
    L.log("SCENE_FAIL " .. name .. " (not loaded yet)")
    L.log("WARP " .. id .. " -> " .. target .. " frame " .. L.frame)
  else
    if second and id == IDS.setting_01 then memory.setregister("arm9.r1", IDS[second]) end
    L.log("CHANGE " .. id .. " frame " .. L.frame)
  end
end)

local function name_arg()
  local a, s = memory.getregister("arm9.r1"), ""
  while memory.readbyte(a) ~= 0 and #s < 40 do s = s .. string.char(memory.readbyte(a)); a = a + 1 end
  return s
end

-- which message files a screen opens: loadMsg(obj, const char *name): /Msg/<name>.fmg
L.on_exec(0x20210d4, function()
  local s = name_arg()
  L.log("MSG " .. s .. " frame " .. L.frame)
  if paper and s:match("news_") then proven(L.frame) end
end)

-- the newspaper scene's first call; the global object's +1C/+1D pick the paper and page
if paper then
  L.on_exec(0x20295cc, function()
    if memory.getregister("arm9.r14") ~= 0x202d618 then return end
    local obj = memory.readdword(0x20b7ae4)
    memory.writebyte(obj + 0x1c, tonumber(paper))
    memory.writebyte(obj + 0x1d, tonumber(page))
  end)
end

L.on_exec(LOAD_LAYOUT, function()
  local s = name_arg()
  L.log("LOAD " .. s .. " frame " .. L.frame)
  if tap then
    if tapped and (not tap[3] or s == tap[3]) then proven(L.frame) end
  elseif not start and s == (base == "sums_List" and "game_List" or base) then -- the game gives both puzzle lists one name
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
local SPRINTF, MTB_RETURN, HMES_RETURN = 0x2020500, 0x205aef0, 0x20537d0
local swapped = false
-- 推理 (rub his head, one long stroke of 2000 px): with "+", a scene without a hint gets the chapter's first one
if unlock then
  L.on_exec(0x2059dac, function()
    local hint = memory.getregister("arm9.r0") + 0x1f6
    if memory.readword(hint) == 0 then memory.writeword(hint, tonumber(HINT or 1000)) end
  end)
end
if unlock and not story then -- flag (1, 0x65), "story finished": the save card says "The End"
  L.on_exec(0x20198fc, function()
    local flags = memory.readdword(memory.readdword(0x20b7ae4) + 4) + 0x4c
    memory.writedword(flags, bit.bor(memory.readdword(flags), 0x20))
  end)
end
if story then -- the save card's chapter and place: a warp leaves both at 0, and 0 hides their lines
  L.on_exec(0x20198fc, function()
    if memory.getregister("arm9.r14") ~= 0x2044f44 then return end
    memory.writebyte(memory.getregister("arm9.r13") + 0x54, tonumber(chapter))
    memory.writebyte(memory.readdword(memory.getregister("arm9.r5") + 4) + 0x65c, 1)
    memory.writeword(memory.getregister("arm9.r6") + 0xddc, 10)
  end)
end
L.on_exec(SPRINTF, function()
  if chapter and memory.getregister("arm9.r14") == HMES_RETURN then memory.setregister("arm9.r2", tonumber(chapter)) end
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
  if not tap and loaded == base then proven(L.frame) end
end)
