import CriminalCommunity.Basic
import CriminalCommunity.Generated

open CriminalCommunity.Generated

/-
`lake build` elaborates every theorem.
These commands record the axioms of one theorem of each kind.
`tools/verify.py` prints the axioms of every theorem.
-/

#print axioms bounds_ok
#print axioms sentence_caps_ok
#print axioms daily_caps_ok
#print axioms range_count
#print axioms sentence_cap_count
#print axioms daily_cap_count
#print axioms CriminalCommunity.Hour.le_refl
#print axioms CriminalCommunity.eight_community_hours_are_not_one_hour
