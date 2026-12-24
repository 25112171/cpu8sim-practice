from core.combinational.adders import (
    bits8_to_int, carry_lookahead_adder_8, int_to_bits8, ripple_carry_adder_8,
)
from core.combinational.alu8 import alu8

def _to_signed8(x: int) -> int:
    return x - 256 if x >= 128 else x

def test_exhaustive_rca_and_cla_all_65536_pairs() -> None:
    bits_table = [int_to_bits8(i) for i in range(256)]
    for a_val in range(256):
        a_bits = bits_table[a_val]
        for b_val in range(256):
            b_bits = bits_table[b_val]
            for cin in (0, 1):
                exp = a_val + b_val + cin
                r = ripple_carry_adder_8(a_bits, b_bits, cin)
                c = carry_lookahead_adder_8(a_bits, b_bits, cin)
                assert bits8_to_int(r[0]) == (exp & 0xFF)
                assert r[1] == ((exp >> 8) & 1)
                assert r == c

def test_exhaustive_alu_add_sub_all_65536_pairs() -> None:
    bits_table = [int_to_bits8(i) for i in range(256)]
    for a_val in range(256):
        a_bits = bits_table[a_val]; sa = _to_signed8(a_val)
        for b_val in range(256):
            b_bits = bits_table[b_val]; sb = _to_signed8(b_val)
            add_out = alu8(a_bits, b_bits, "ADD", adder_mode="cla")
            exp_add = a_val + b_val; res_add = bits8_to_int(add_out.result)
            assert res_add == (exp_add & 0xFF)
            assert add_out.flags.c == ((exp_add >> 8) & 1)
            assert add_out.flags.z == int(res_add == 0)
            assert add_out.flags.n == ((res_add >> 7) & 1)
            assert add_out.flags.v == int(not (-128 <= sa + sb <= 127))
            sub_out = alu8(a_bits, b_bits, "SUB", adder_mode="cla")
            exp_sub_u = a_val + (b_val ^ 0xFF) + 1; res_sub = bits8_to_int(sub_out.result)
            assert res_sub == ((a_val - b_val) & 0xFF)
            assert sub_out.flags.c == ((exp_sub_u >> 8) & 1)
            assert sub_out.flags.z == int(res_sub == 0)
            assert sub_out.flags.n == ((res_sub >> 7) & 1)
            assert sub_out.flags.v == int(not (-128 <= sa - sb <= 127))