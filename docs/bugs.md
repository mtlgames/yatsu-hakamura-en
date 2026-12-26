# Bugs

## Agent playtest of the 1.0 candidate, 2026-12-26 (sessions `work/playtest/ch00` to `ch09`)

Five playtesters started chapters 0 to 9 from warp states. No blockers or freezes. Only chapter 9 was played to its
end; the others were sampled (every line is covered by the phase-8 tours).

- [x] ch01 0005 - hint bar showed Japanese in the Key Phrases tutorial (`hmes01:1`, classed unused): the 25 `hmes01` prompts below 1000 are translated (`tools/formats.py`)
- [x] ch05 0020 - Kuno's note ran past the torn edge of the paper: narrower, smaller lettering (`gfx/documents.tsv`)
- [x] ch04 0022 - "You curse on us all..." was ungrammatical: "You god of pestilence...!"
- [x] ch03 0008 - Noriko's "Oniisama" means Shintaro there: waived: the story review found Kindaichi takes it to mean Tatsuya, and later scenes turn on that word
- [x] ch00 0018 - "eight graves of the gods of the Eight Graves": waived: that is what the Japanese says
- [x] ch00 0001 - "Hankyu" and "Line" far apart on the station panorama: waived: two separate signs in the original art
- [x] ch00 0021 - a hatched headline box in the enlarged newspaper after the tutorial: waived: the box the tutorial points at
- [x] ch01/ch07 - newspaper page thumbnails show tiny dot columns: waived: unreadable at that size, in the original too
- [x] ch04 - thumbnail headline is shorter than the enlarged one: waived: the thumbnail has less room
- [x] ch02 - the top of "!" stands above the capitals: waived: the game's own glyph (D12)
- [x] ch02/ch06 - the tutorial's "End" arrow covers part of "Swap Screens": waived: the game's own layout, on screen during the tutorial only
- [x] ch06 0004 - a tall speech bubble overlaps the "Asking" title: waived: the game places the bubble
- [x] ch07 0000 - chapter card without a final period: waived: a date-and-place caption
- [x] ch07 0018 - "Began at House of West": waived: the key-phrase strip is 145 px, the full sentence does not fit
- [x] ch09 0007 - credits lines doubled for single frames: waived: screen tearing; the encoded frames are clean
- [x] ch08 0028 - a key phrase snapped back: waived: the tester's drag was too slow; a flick works
