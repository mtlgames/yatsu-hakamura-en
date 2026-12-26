-- Every spoken line of one story script, in table order, through the game's own balloons (tools/debug/lines.py runs it).
--   emu.py ROM --script tools/debug/warp.lua --script tools/debug/lines.lua --var "SCENE='s05_01_00'" --var FROM=0
-- The script keeps its opening commands (background, fade); the rest become "show message N" for every record with
-- text from FROM on. LAST in the log is the last record this run could hold: the next run starts after it.
-- Shots are rNNN.png (record number), "SHOW NNN" logs a record while the game's own script is on it.
local SETTLE, WAIT = tonumber(SETTLE or 28), 90 -- frames from a line's start to its shot (22 catches a balloon still
                                                -- moving, 28 = 36); from a tap that did nothing to the next one
local STALL = 900          -- frames without a new line: give up instead of running out --frames
local PATH = 0x2020500    -- sprintf that builds the .mtb's path; r6 = script object: +4 the loaded .mtb, +8 its next command
local object, table_at, last, settle, shown, shown_op, shown_at, done, tap_at
-- hooks at the loader's and the message routine's own code can miss under JIT, so on_frame watches the script object

-- jumps, and 0x58, which hands a cave over to the player; the fades have to stay, or the screen is black
local function nop(op) return op >= 0x20 and op <= 0x2f or op == 0x58 end

L.on_exec(PATH, function()
  if memory.getregister("arm9.r14") == 0x205aef0 and not object then object = memory.getregister("arm9.r6") end
end)

local function rewrite(d, next_op)
  local count, records = memory.readword(d + 12), memory.readword(d + 14)
  local ops = memory.readdword(d + 16)
  table_at = memory.readdword(d + 20)
  local at = (next_op - ops) / 4 -- the commands before it have run already
  if memory.readbyte(next_op) == 0x80 then -- and this one may be on screen: let it finish, its record comes again below
    at = at + 1
  end
  while at < count and memory.readbyte(ops + 4 * at) ~= 0x80 do
    if nop(memory.readbyte(ops + 4 * at)) then memory.writebyte(ops + 4 * at, 2) end -- 2: no such command, skipped
    at = at + 1
  end
  if at > count - 2 then at = math.min(at, 8) end
  memory.writedword(ops + 4 * at, 0x00040063) -- fade in: some openings leave the screen black
  at = at + 1
  local seen = {} -- a string several records share is shown once
  for k = 0, records - 1 do
    if at >= count - 1 then break end
    local text = memory.readdword(table_at + 16 * k + 12)
    local again = seen[text]
    seen[text] = true
    if text ~= 0 and not again and k >= FROM then
      -- no portrait: the commands that put people to the sides are gone, and one in the middle covers the balloon
      for b = 2, 4 do memory.writebyte(table_at + 16 * k + b, 0) end
      local flags = memory.readbyte(table_at + 16 * k + 9)
      if flags % 4 >= 2 then memory.writebyte(table_at + 16 * k + 9, flags - 2) end -- bit 1: goes on by itself, before the shot
      memory.writedword(ops + 4 * at, 0x80 + k * 0x10000)
      at, last = at + 1, k
    end
  end
  while at < count do memory.writedword(ops + 4 * at, 0xff); at = at + 1 end
  memory.writedword(0x2027580, 0xe3a00000) -- mov r0, #0: the whole text at once
  L.log("LAST " .. tostring(last))
  if not last then L.stop() end
end

local function watch() -- the game's own command pointer rests on "show message N" while N is on screen
  local op = memory.readdword(object + 8)
  if op == shown_op or memory.readbyte(op) ~= 0x80 then return end
  shown_op, shown, shown_at, tap_at = op, memory.readword(op + 2), L.frame, nil
  settle = SETTLE + memory.readbyte(table_at + 16 * shown + 7) -- byte 7: frames the balloon takes to appear
  L.log(string.format("SHOW %d frame %d", shown, L.frame))
end

L.skip_render(true)
L.on_frame(function(n)
  if object and not table_at then
    local d, next_op = memory.readdword(object + 4), memory.readdword(object + 8)
    if d ~= 0 and next_op > d then rewrite(d, next_op) end
  end
  if done then return end
  if table_at then watch() end
  if n > (shown_at or 1200) + STALL then L.log("STALL"); done = true; L.stop(); return end
  if not shown_at then return end
  if tap_at then
    if n >= tap_at + WAIT then L.press("t128,96", 6); tap_at = n; L.log("AGAIN " .. shown) end
  elseif n == shown_at + settle - 3 then
    L.skip_render(false)
  elseif n >= shown_at + settle then
    L.shot(string.format("r%03d", shown))
    L.skip_render(true)
    if shown == last then done = true; L.log("DONE"); L.stop(); return end
    L.press("t128,96", 6)
    tap_at = n
  end
end)
