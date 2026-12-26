-- Logs every string the game draws: "DRAW <text as UTF-16 hex>". Run with --debugger, or JIT misses calls.
-- 0x20254FC draws the next character of a string (r1 = its address); a new address chain is a new string.
-- "FETCH <file> <id>" is a message looked up in a Msg/*.fmg, drawn or not.
-- "FILE <path> frame <n>" is every file opened.
-- "BREAK <letter as hex>": a line reached the edge of its box, so the game started a new one, in mid-word.
L.on_exec(0x200b918, function() -- openFile(file, path)
  local at, out = memory.getregister("arm9.r1"), ""
  while memory.readbyte(at) ~= 0 and #out < 80 do
    out = out .. string.char(memory.readbyte(at))
    at = at + 1
  end
  L.log("FILE " .. out .. " frame " .. L.frame)
end)
local names, loading = {}, nil
L.on_exec(0x20210d4, function() -- loadMsg(object, name)
  local at = memory.getregister("arm9.r1")
  loading = ""
  while memory.readbyte(at) ~= 0 and #loading < 40 do
    loading = loading .. string.char(memory.readbyte(at))
    at = at + 1
  end
end)
L.on_exec(0x2021110, function() names[memory.getregister("arm9.r0")] = loading end) -- its file is in memory at r0
L.on_exec(0x202aac8, function() -- find(out, file, id)
  local file = memory.getregister("arm9.r1")
  L.log(string.format("FETCH %s %d", names[file] or string.format("%x", file), memory.getregister("arm9.r2")))
end)
local expected, seen, drawing = {}, {}, false
L.on_exec(0x20254fc, function()
  drawing = true
  local object, at = memory.getregister("arm9.r0"), memory.getregister("arm9.r1")
  local before = expected[object]
  expected[object] = at
  if at == 0 then return end
  if before and at > before and at - before <= 24 then -- the same string goes on (a code is long), or the next one in memory
    local ends = false
    for k = before, at - 2, 2 do ends = ends or memory.readword(k) == 0 end
    if not ends then return end
  end
  local out = {}
  for k = 0, 1023 do
    local c = memory.readword(at + 2 * k)
    if c == 0 then break end
    out[#out + 1] = string.format("%04x", c)
  end
  local text = table.concat(out)
  if text ~= "" and not seen[text] then
    seen[text] = true
    L.log("DRAW " .. text)
  end
end)
L.on_exec(0x2024f4c, function()
  if not drawing then return end
  L.log(string.format("BREAK %04x frame %d at %d of %d", memory.getregister("arm9.r5"), L.frame,
    memory.getregister("arm9.r4"), memory.readword(memory.getregister("arm9.r9") + 0x36)))
end)
L.on_exec(0x2025578, function() drawing = false end) -- the same work, only to measure a string
