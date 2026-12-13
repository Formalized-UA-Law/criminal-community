/-
Community service in the Criminal Code, counted in hours.

An hour is a positive reduced rational. Ordering compares the cross
products and does not scale an hour into a day or a year. A range stores
both ends of ``від A до B годин``. A cap stores only the high end.
`perDay` marks ``N годин на день``: the day is not a second unit.
`part = 0` means the article has no numbered `N\.` line before the record.
-/
namespace CriminalCommunity

structure Hour where
  num : Nat
  den : Nat
deriving Repr, DecidableEq, BEq, Inhabited

def Hour.wf (h : Hour) : Bool :=
  decide (0 < h.num) && decide (0 < h.den) && decide (Nat.gcd h.num h.den = 1)

def Hour.le (a b : Hour) : Bool :=
  decide (a.num * b.den ≤ b.num * a.den)

def Hour.eq (a b : Hour) : Bool :=
  decide (a.num = b.num) && decide (a.den = b.den)

/-- Both ends of ``від A до B годин``. -/
structure HourBound where
  code : Nat
  headingOrdinal : Nat
  part : Nat
  index : Nat
  line : Nat
  low : Hour
  high : Hour
  excluded : Bool
deriving Repr, DecidableEq, BEq

/-- High end only. `perDay` is the daily cap, not the sentence. -/
structure HourCap where
  code : Nat
  headingOrdinal : Nat
  part : Nat
  index : Nat
  line : Nat
  high : Hour
  perDay : Bool
  excluded : Bool
deriving Repr, DecidableEq, BEq

def boundsOk (xs : List HourBound) : Bool :=
  xs.all fun item =>
    Hour.wf item.low && Hour.wf item.high &&
      Hour.le item.low item.high &&
      decide (0 < item.code) &&
      decide (0 < item.headingOrdinal) &&
      decide (0 < item.index) &&
      decide (0 < item.line)

def sentenceCapsOk (xs : List HourCap) : Bool :=
  xs.all fun item =>
    Hour.wf item.high &&
      decide (item.perDay = false) &&
      decide (0 < item.code) &&
      decide (0 < item.headingOrdinal) &&
      decide (0 < item.index) &&
      decide (0 < item.line)

def dailyCapsOk (xs : List HourCap) : Bool :=
  xs.all fun item =>
    Hour.wf item.high &&
      decide (item.perDay = true) &&
      decide (0 < item.code) &&
      decide (0 < item.headingOrdinal) &&
      decide (0 < item.index) &&
      decide (0 < item.line)

theorem Hour.le_refl (a : Hour) : Hour.le a a = true := by
  unfold Hour.le
  exact decide_eq_true (Nat.le_refl (a.num * a.den))

theorem Hour.eq_false_of_num_ne (a b : Hour) (h : a.num ≠ b.num) :
    Hour.eq a b = false := by
  unfold Hour.eq
  rw [decide_eq_false h]
  rfl

/-- Article 56 writes the general sentence as sixty to two hundred forty hours. -/
theorem sixty_hours_are_below_two_hundred_forty :
    Hour.le { num := 60, den := 1 } { num := 240, den := 1 } = true := by
  decide

/-- Article 72 writes eight community hours beside one day of another punishment.
This kernel has no day, so eight hours stay eight hours. -/
theorem eight_community_hours_are_not_one_hour :
    Hour.eq { num := 8, den := 1 } { num := 1, den := 1 } = false := by
  decide

theorem unreduced_pair_is_not_an_hour :
    Hour.wf { num := 2, den := 2 } = false := by
  decide

/-- Equal cross products are not the same writing of the fraction. -/
theorem two_hours_over_two_match_one_hour_without_being_the_same :
    Hour.le { num := 2, den := 2 } { num := 1, den := 1 } = true ∧
      Hour.le { num := 1, den := 1 } { num := 2, den := 2 } = true ∧
      Hour.eq { num := 2, den := 2 } { num := 1, den := 1 } = false := by
  decide

end CriminalCommunity
