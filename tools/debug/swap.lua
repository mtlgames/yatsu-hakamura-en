-- Strings a tour cannot reach (error messages, branches), in the box the game would use: SWAP="500=502" makes every
-- look-up of message 500 in Msg/help.fmg return 502. Needs --debugger; load it before drawlog.lua, which logs the result.
local from, to = SWAP:match("^(%d+)=(%d+)$")
from, to = tonumber(from), tonumber(to)
local name, help
L.on_exec(0x20210d4, function() -- loadMsg(object, name)
  local at = memory.getregister("arm9.r1")
  name = ""
  while memory.readbyte(at) ~= 0 and #name < 40 do name = name .. string.char(memory.readbyte(at)); at = at + 1 end
end)
L.on_exec(0x2021110, function() if name == "help" then help = memory.getregister("arm9.r0") end end)
L.on_exec(0x202aac8, function() -- find(out, file, id)
  if memory.getregister("arm9.r1") == help and memory.getregister("arm9.r2") == from then
    memory.setregister("arm9.r2", to)
  end
end)
