namespace CPU8Sim

def bitToNat (b : Bool) : Nat :=
  if b then 1 else 0

def bitsToNat : List Bool → Nat
  | []      => 0
  | b :: bs => bitToNat b + 2 * bitsToNat bs

def notBits : List Bool → List Bool
  | []      => []
  | b :: bs => (!b) :: notBits bs

theorem notBits_length (bs : List Bool) :
    (notBits bs).length = bs.length := by
  induction bs with
  | nil => rfl
  | cons _ bs ih => simp [notBits, ih]

def fullAdder (a b cin : Bool) : Bool × Bool :=
  let s := xor (xor a b) cin
  let c := (a && b) || (b && cin) || (a && cin)
  (s, c)

theorem fullAdder_correct (a b cin : Bool) :
    let (s, c) := fullAdder a b cin
    bitToNat s + 2 * bitToNat c = bitToNat a + bitToNat b + bitToNat cin := by
  cases a <;> cases b <;> cases cin <;> rfl

def rippleCarryAdder : List Bool → List Bool → Bool → List Bool × Bool
  | [], [], cin         => ([], cin)
  | a :: as, b :: bs, cin =>
      let (s, c1)  := fullAdder a b cin
      let (ss, c2) := rippleCarryAdder as bs c1
      (s :: ss, c2)
  | _, _, cin           => ([], cin)

theorem rippleCarryAdder_correct (as bs : List Bool) (cin : Bool)
    (h : as.length = bs.length) :
    let (ss, cout) := rippleCarryAdder as bs cin
    bitsToNat ss + (2 ^ as.length) * bitToNat cout =
      bitsToNat as + bitsToNat bs + bitToNat cin := by
  induction as generalizing bs cin with
  | nil =>
      cases bs with
      | nil =>
          simp [rippleCarryAdder, bitsToNat]
      | cons _ _ =>
          contradiction
  | cons a as ih =>
      cases bs with
      | nil =>
          contradiction
      | cons b bs =>
          simp only [List.length_cons, Nat.succ.injEq] at h
          unfold rippleCarryAdder
          have hfa := fullAdder_correct a b cin
          have hih := ih bs (fullAdder a b cin).2 h
          dsimp only at hfa hih ⊢
          simp only [bitsToNat, List.length_cons, Nat.pow_succ]
          have hmul :
              (2 ^ as.length * 2) * bitToNat (rippleCarryAdder as bs (fullAdder a b cin).2).2 =
              2 * ((2 ^ as.length) * bitToNat (rippleCarryAdder as bs (fullAdder a b cin).2).2) := by
            ac_rfl
          rw [hmul]
          omega

theorem bitsToNat_lt_pow2 (bs : List Bool) :
    bitsToNat bs < 2 ^ bs.length := by
  induction bs with
  | nil =>
      simp [bitsToNat]
  | cons b bs ih =>
      simp only [bitsToNat, List.length_cons, Nat.pow_succ]
      cases b <;> simp [bitToNat] <;> omega

theorem bitsToNat_notBits (bs : List Bool) :
    bitsToNat (notBits bs) + bitsToNat bs + 1 = 2 ^ bs.length := by
  induction bs with
  | nil =>
      simp [notBits, bitsToNat]
  | cons b bs ih =>
      simp only [notBits, bitsToNat, List.length_cons, Nat.pow_succ]
      cases b <;> simp [bitToNat] <;> omega

theorem sub_twos_complement_mod (as bs : List Bool)
    (h : as.length = bs.length) :
    let (ss, _) := rippleCarryAdder as (notBits bs) true
    bitsToNat ss = (bitsToNat as + 2 ^ as.length - bitsToNat bs) % 2 ^ as.length := by
  have hlen_not : as.length = (notBits bs).length := by
    rw [notBits_length, h]
  have hadd := rippleCarryAdder_correct as (notBits bs) true hlen_not
  have hnot := bitsToNat_notBits bs
  have hlt  := bitsToNat_lt_pow2 bs
  have hss_lt : bitsToNat (rippleCarryAdder as (notBits bs) true).1 < 2 ^ as.length := by
    have hlen_out :
        (rippleCarryAdder as (notBits bs) true).1.length = as.length := by
      have aux : ∀ (xs ys : List Bool) (c : Bool), xs.length = ys.length →
          (rippleCarryAdder xs ys c).1.length = xs.length := by
        intro xs
        induction xs with
        | nil =>
            intro ys c hxy
            cases ys with
            | nil => simp [rippleCarryAdder]
            | cons _ _ => contradiction
        | cons x xs ihx =>
            intro ys c hxy
            cases ys with
            | nil => contradiction
            | cons y ys =>
                simp only [List.length_cons, Nat.succ.injEq] at hxy
                simp [rippleCarryAdder, ihx ys (fullAdder x y c).2 hxy]
      exact aux as (notBits bs) true hlen_not
    rw [← hlen_out]
    exact bitsToNat_lt_pow2 _
  dsimp only at hadd ⊢
  rw [← h] at hnot hlt
  have hsum :
      bitsToNat (rippleCarryAdder as (notBits bs) true).1 +
        (2 ^ as.length) * bitToNat (rippleCarryAdder as (notBits bs) true).2 =
      bitsToNat as + 2 ^ as.length - bitsToNat bs := by
    have htrue : bitToNat true = 1 := rfl
    rw [htrue] at hadd
    omega
  rw [← hsum]
  rw [Nat.add_mul_mod_self_left]
  exact (Nat.mod_eq_of_lt hss_lt).symm

theorem signed_overflow_iff_xor (a_sign b_sign c_prev : Bool) :
    let (s_sign, c_out) := fullAdder a_sign b_sign c_prev
    ((a_sign == b_sign) && (s_sign != a_sign)) = xor c_out c_prev := by
  cases a_sign <;> cases b_sign <;> cases c_prev <;> rfl

end CPU8Sim
