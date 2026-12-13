import CriminalCommunity.Basic

set_option maxHeartbeats 0
set_option maxRecDepth 20000

namespace CriminalCommunity.Generated

open CriminalCommunity

/- Corpus commit `736055ecb1cecf8a1a739a04ae59545ebcbd44fd`. -/

def hourBounds : List HourBound := [
  { code := 560000, headingOrdinal := 1, part := 2, index := 1, line := 1365, low := { num := 60, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1000000, headingOrdinal := 1, part := 1, index := 1, line := 2970, low := { num := 30, den := 1 }, high := { num := 120, den := 1 }, excluded := false },
  { code := 1230000, headingOrdinal := 1, part := 0, index := 1, line := 3648, low := { num := 150, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1240000, headingOrdinal := 1, part := 0, index := 1, line := 3660, low := { num := 150, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1250000, headingOrdinal := 1, part := 2, index := 2, line := 3678, low := { num := 150, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1260100, headingOrdinal := 1, part := 0, index := 1, line := 3708, low := { num := 150, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1280000, headingOrdinal := 1, part := 0, index := 1, line := 3750, low := { num := 150, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1340000, headingOrdinal := 1, part := 1, index := 1, line := 3861, low := { num := 100, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1360000, headingOrdinal := 1, part := 1, index := 1, line := 3918, low := { num := 150, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1640000, headingOrdinal := 1, part := 1, index := 1, line := 4776, low := { num := 80, den := 1 }, high := { num := 120, den := 1 }, excluded := false },
  { code := 1640000, headingOrdinal := 1, part := 2, index := 2, line := 4782, low := { num := 120, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1650000, headingOrdinal := 1, part := 1, index := 1, line := 4797, low := { num := 80, den := 1 }, high := { num := 120, den := 1 }, excluded := false },
  { code := 1650000, headingOrdinal := 1, part := 2, index := 2, line := 4803, low := { num := 120, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1740000, headingOrdinal := 1, part := 0, index := 1, line := 4941, low := { num := 120, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1780000, headingOrdinal := 1, part := 0, index := 1, line := 5025, low := { num := 60, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1790000, headingOrdinal := 1, part := 0, index := 1, line := 5037, low := { num := 60, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1800000, headingOrdinal := 1, part := 1, index := 1, line := 5049, low := { num := 120, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1850000, headingOrdinal := 1, part := 1, index := 1, line := 5148, low := { num := 80, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1860000, headingOrdinal := 1, part := 1, index := 1, line := 5196, low := { num := 120, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1900000, headingOrdinal := 1, part := 1, index := 1, line := 5316, low := { num := 200, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1940000, headingOrdinal := 1, part := 1, index := 1, line := 5421, low := { num := 120, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 1950000, headingOrdinal := 1, part := 0, index := 1, line := 5463, low := { num := 60, den := 1 }, high := { num := 120, den := 1 }, excluded := false },
  { code := 1970000, headingOrdinal := 1, part := 0, index := 1, line := 5487, low := { num := 120, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 2470000, headingOrdinal := 1, part := 0, index := 1, line := 6849, low := { num := 120, den := 1 }, high := { num := 200, den := 1 }, excluded := false },
  { code := 2480000, headingOrdinal := 1, part := 1, index := 1, line := 6861, low := { num := 160, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 2630000, headingOrdinal := 1, part := 2, index := 1, line := 7455, low := { num := 120, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 3190000, headingOrdinal := 1, part := 1, index := 1, line := 8931, low := { num := 160, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 3540000, headingOrdinal := 1, part := 2, index := 2, line := 9792, low := { num := 100, den := 1 }, high := { num := 200, den := 1 }, excluded := false },
  { code := 3540000, headingOrdinal := 1, part := 3, index := 3, line := 9798, low := { num := 100, den := 1 }, high := { num := 200, den := 1 }, excluded := false },
  { code := 3540000, headingOrdinal := 1, part := 4, index := 4, line := 9804, low := { num := 160, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 3660200, headingOrdinal := 1, part := 1, index := 1, line := 10290, low := { num := 150, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 3660200, headingOrdinal := 1, part := 2, index := 2, line := 10296, low := { num := 150, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 3660300, headingOrdinal := 1, part := 0, index := 1, line := 10311, low := { num := 150, den := 1 }, high := { num := 240, den := 1 }, excluded := false },
  { code := 3680300, headingOrdinal := 1, part := 1, index := 1, line := 10401, low := { num := 100, den := 1 }, high := { num := 200, den := 1 }, excluded := false },
  { code := 3680400, headingOrdinal := 1, part := 1, index := 1, line := 10437, low := { num := 100, den := 1 }, high := { num := 200, den := 1 }, excluded := false },
]

def sentenceCaps : List HourCap := [
  { code := 1250000, headingOrdinal := 1, part := 1, index := 1, line := 3672, high := { num := 200, den := 1 }, perDay := false, excluded := false },
  { code := 1260000, headingOrdinal := 1, part := 1, index := 1, line := 3690, high := { num := 200, den := 1 }, perDay := false, excluded := false },
  { code := 1320000, headingOrdinal := 1, part := 0, index := 1, line := 3825, high := { num := 240, den := 1 }, perDay := false, excluded := false },
  { code := 1390000, headingOrdinal := 1, part := 1, index := 1, line := 3969, high := { num := 200, den := 1 }, perDay := false, excluded := false },
  { code := 1450000, headingOrdinal := 1, part := 0, index := 1, line := 4092, high := { num := 240, den := 1 }, perDay := false, excluded := false },
  { code := 1680000, headingOrdinal := 1, part := 1, index := 1, line := 4836, high := { num := 240, den := 1 }, perDay := false, excluded := false },
  { code := 1920000, headingOrdinal := 1, part := 1, index := 1, line := 5388, high := { num := 240, den := 1 }, perDay := false, excluded := false },
  { code := 1930000, headingOrdinal := 1, part := 1, index := 1, line := 5409, high := { num := 240, den := 1 }, perDay := false, excluded := false },
  { code := 3540000, headingOrdinal := 1, part := 1, index := 1, line := 9786, high := { num := 100, den := 1 }, perDay := false, excluded := false },
  { code := 3600000, headingOrdinal := 1, part := 1, index := 1, line := 9951, high := { num := 120, den := 1 }, perDay := false, excluded := false },
]

def dailyCaps : List HourCap := [
  { code := 560000, headingOrdinal := 1, part := 2, index := 2, line := 1365, high := { num := 4, den := 1 }, perDay := true, excluded := false },
  { code := 1000000, headingOrdinal := 1, part := 1, index := 2, line := 2970, high := { num := 2, den := 1 }, perDay := true, excluded := false },
]

theorem bounds_ok : boundsOk hourBounds = true := by decide
theorem sentence_caps_ok : sentenceCapsOk sentenceCaps = true := by decide
theorem daily_caps_ok : dailyCapsOk dailyCaps = true := by decide

theorem range_count : hourBounds.length = 35 := rfl
theorem sentence_cap_count : sentenceCaps.length = 10 := rfl
theorem daily_cap_count : dailyCaps.length = 2 := rfl

theorem daily_cap_is_below_every_sentence_low :
    dailyCaps.all (fun cap => hourBounds.all (fun bound => Hour.le cap.high bound.low)) = true := by
  decide

end CriminalCommunity.Generated
