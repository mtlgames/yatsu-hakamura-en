-- With warp.lua and any story script: run the commands in OPS ("90 0 282,8b 0 54,..": op, first byte, argument) one by
-- one instead of the script's own, WAIT frames each, a shot before the next. tools/debug/pictures.py runs it.
-- A command that waits for the player is pushed on after 300 frames. Shots pNNN.png, NNN = position in OPS from 0.
-- Commands: 90 0 N shows picture N of NameData table 3 (from 1), fe E N effect picture N (from 1) of table 6 with effect E (how
-- and where it comes) and takes it away, fd 0 N the same with paper N of Cut_1_30 (what Kindaichi holds up).
local WAIT = tonumber(WAIT or 90)
local STEP = 12 -- bytes of the script an op takes: the command, the wait, the clearing of an effect picture
local object, start, count, shown, since = nil, nil, 0, nil, 0
local ops = {}
for op, a, b in OPS:gmatch("(%x+) (%d+) (%d+)") do ops[#ops + 1] = { tonumber(op, 16), tonumber(a), tonumber(b) } end

L.on_exec(0x2020500, function()
  if memory.getregister("arm9.r14") == 0x205aef0 and not object then object = memory.getregister("arm9.r6") end
end)

-- Message record N without words: effect picture `picture` comes (effect `kind`, mode 0x22) or goes (0, 0x62).
local function effect(records, n, picture, kind, mode)
  local record = records + 16 * n
  memory.writedword(record, 0)
  memory.writedword(record + 4, 0x01000000 + picture * 0x10000 + kind * 0x100)
  memory.writedword(record + 8, 0x001f0000 + mode * 0x100)
  memory.writedword(record + 12, 0)
end

-- The same for a paper in Kindaichi's hand: "speaker" 56, frame N of Cut_1_30 (record byte 2).
local function paper(records, n, frame, place, how)
  local record = records + 16 * n
  memory.writedword(record, 0x38 + frame * 0x10000 + place * 0x1000000)
  memory.writedword(record + 4, how)
  memory.writedword(record + 8, 0x001f0300)
  memory.writedword(record + 12, 0)
end

local function rewrite(d)
  start = memory.readdword(d + 16)
  while count < memory.readword(d + 12) and memory.readbyte(start + 4 * count) ~= 0x80 do count = count + 1 end
  for k = 0, count - 1 do -- the script's opening stays (it lights the screen), without its jumps
    local op = memory.readbyte(start + 4 * k)
    if op >= 0x20 and op <= 0x2f then memory.writebyte(start + 4 * k, 2) end
  end
  start = start + 4 * count
  if count + STEP / 4 * #ops >= memory.readword(d + 12) or 2 * #ops > memory.readword(d + 14) then
    L.fail("pictures.lua: too many commands for this script")
  end
  local records = memory.readdword(d + 20)
  for k, op in ipairs(ops) do
    local at, clear = start + STEP * (k - 1), 2 -- 2 does nothing
    if op[1] == 0xfd then
      paper(records, 2 * k - 2, op[3], 6, 5)
      paper(records, 2 * k - 1, op[3], 9, 0)
      op, clear = { 0x80, 0, 2 * k - 2 }, 0x80 + (2 * k - 1) * 0x10000
    elseif op[1] == 0xfe then
      effect(records, 2 * k - 2, op[3], op[2], 0x22)
      effect(records, 2 * k - 1, op[3], 0, 0x62)
      op, clear = { 0x80, 0, 2 * k - 2 }, 0x80 + (2 * k - 1) * 0x10000
    end
    memory.writedword(at, op[1] + op[2] * 0x100 + op[3] * 0x10000)
    memory.writedword(at + 4, 0x7f + WAIT * 0x10000)
    memory.writedword(at + 8, clear)
  end
  memory.writedword(start + STEP * #ops, 0xff)
end

-- the script is in memory (r6 = object) and nothing has read it: the game fetches the papers it finds there beforehand
L.on_exec(0x205afa0, function()
  if object and not start then rewrite(memory.readdword(memory.getregister("arm9.r6") + 4)) end
end)

L.on_frame(function(n)
  if not start then return end
  local at = memory.readdword(object + 8)
  if at ~= shown then
    shown, since = at, n
    if at >= start and (at - start) % STEP == 0 and at < start + STEP * #ops then
      L.log("OP " .. (at - start) / STEP .. " frame " .. n)
    end
  end
  if at < start then
    if n > since + 400 then memory.writedword(object + 8, at + 4) end
    return
  end
  local k = math.floor((at - start) / STEP)
  if k >= #ops then L.stop() return end
  if (at - start) % STEP == 4 and n == since + WAIT - 8 then L.shot(string.format("p%03d", k)) end
  if (at - start) % STEP ~= 4 and n > since + 300 then
    L.log("PUSHED " .. k)
    memory.writedword(object + 8, at + 4)
  end
end)
