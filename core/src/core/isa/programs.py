from __future__ import annotations

# 1. Dãy Fibonacci: tính F(n) tại ACC và RAM[0x80] (mặc định n = 7 -> F(7) = 13; RAM[0x82] giữ F(n+1))
# RAM: 0x80 = a (kết quả F(n)), 0x81 = b, 0x82 = temp (F(n+1)), 0x83 = n, 0x84 = hằng số 1
FIBONACCI_ASM = """
    LDI 0
    STA 0x80        ; a = 0
    LDI 1
    STA 0x81        ; b = 1
    STA 0x84        ; const_1 = 1
    LDA 0x83        ; kiem tra n == 0
    JZ DONE_ZERO
LOOP:
    LDA 0x83
    JZ DONE
    LDA 0x80
    ADD 0x81        ; temp = a + b
    STA 0x82
    LDA 0x81        ; a = b
    STA 0x80
    LDA 0x82        ; b = temp
    STA 0x81
    LDA 0x83        ; n = n - 1
    SUB 0x84
    STA 0x83
    JMP LOOP
DONE_ZERO:
    LDI 0
    STA 0x80
DONE:
    LDA 0x80        ; ACC = F(n)
    HLT
"""

# 2. UCLN (Euclid bang phep tru): tinh gcd(a, b) voi a = RAM[0x80], b = RAM[0x81]
# Ket qua cuoi cung nam trong ACC va RAM[0x80]
GCD_ASM = """
LOOP:
    LDA 0x80        ; a == 0? -> ket qua la b
    JZ DONE_B
    LDA 0x81        ; b == 0? -> ket qua la a
    JZ DONE_A
    LDA 0x80        ; tinh a - b
    SUB 0x81
    JC A_GE_B       ; C == 1 <=> a >= b
    LDA 0x81        ; nguoc lai b = b - a
    SUB 0x80
    STA 0x81
    JMP LOOP
A_GE_B:
    STA 0x80        ; a = a - b
    JMP LOOP
DONE_B:
    LDA 0x81        ; ACC = b
    HLT
DONE_A:
    LDA 0x80        ; ACC = a
    HLT
"""

# 3. Nhan bang cong va dich bit (8-bit khong dau): res = a * b
# RAM: 0x80 = a (multiplicand), 0x81 = b (multiplier), 0x82 = res (product)
MUL_SHIFT_ADD_ASM = """
    LDI 0
    STA 0x82        ; res = 0
LOOP:
    LDA 0x81        ; b == 0?
    JZ DONE
    SHR             ; b = b >> 1, bit 0 cu vao co C
    STA 0x81
    JC DO_ADD       ; neu bit 0 == 1 thi cong them a vao res
    JMP SHIFT_A
DO_ADD:
    LDA 0x82
    ADD 0x80        ; res = res + a
    STA 0x82
SHIFT_A:
    LDA 0x80
    SHL             ; a = a << 1
    STA 0x80
    JMP LOOP
DONE:
    LDA 0x82        ; ACC = a * b
    HLT
"""