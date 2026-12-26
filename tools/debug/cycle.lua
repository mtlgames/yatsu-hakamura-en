-- Show many strings of one Msg/*.fmg in the one box a screen opens for them: every look-up in FILE gets the next id of
-- ITEMS ("1000,1001,..") instead of its own. HMES: chapter whose hint file is loaded. Needs --debugger; load it before
-- drawlog.lua. tools/debug/boxes_tour.py runs it. After the last id the run ends.
local ids, next_id, base, name, asked = {}, 1, nil, nil, -100
for id in ITEMS:gmatch("%d+") do ids[#ids + 1] = tonumber(id) end
L.on_exec(0x2020500, function() -- sprintf(out, "hmes%02d", chapter)
  if HMES and memory.getregister("arm9.r1") == 0x20b3210 then memory.setregister("arm9.r2", HMES) end
end)
L.on_exec(0x20210d4, function() -- loadMsg(object, name)
  local at = memory.getregister("arm9.r1")
  name = ""
  while memory.readbyte(at) ~= 0 and #name < 40 do name = name .. string.char(memory.readbyte(at)); at = at + 1 end
end)
L.on_exec(0x2021110, function() if name == FILE then base = memory.getregister("arm9.r0") end end)
L.on_exec(0x202aac8, function() -- find(out, file, id)
  if memory.getregister("arm9.r1") ~= base then return end
  if L.frame > asked + 20 and next_id <= #ids then
    next_id = next_id + 1
    L.log("CYCLE " .. ids[next_id - 1] .. " frame " .. L.frame)
    local shot = ids[next_id - 1]
    SHOOT = { at = L.frame + 75, name = string.format("c%04d", shot) }
  end
  asked = L.frame
  memory.setregister("arm9.r2", ids[next_id - 1])
end)
L.on_frame(function(n)
  if SHOOT and n >= SHOOT.at then
    L.shot(SHOOT.name)
    SHOOT = nil
    if next_id > #ids then L.stop() end
  end
end)
