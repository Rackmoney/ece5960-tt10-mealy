## How it works

The machine keeps one of five states and changes it at each rising edge. Pull rst_n low through a rising edge to set A. During the low phase, Z1 is zero. During the high phase, Z1 is high for C with X1 = 1 or E with X1 = 0.

| Present | Next if X1 = 0 | Next if X1 = 1 | Z1 at high clock (X1 = 0, 1) |
|---|---|---|---|
| A (000) | B | D | 0, 0 |
| B (001) | C | E | 0, 0 |
| C (011) | A | A | 0, 1 |
| D (010) | E | C | 0, 0 |
| E (100) | A | A | 1, 0 |

### Pin assignments

X1 is ui[0]. uo[2:0] carries Y3, Y2 and Y1 in descending bit order. Z1 is uo[3]. CLK is the dedicated clock, and RST_N is the dedicated active-low synchronous reset. Unused outputs are tied low and bidirectional output drivers are disabled.

## How to test

Clock once with reset low and observe 000. Release reset. Sample the state after each rising edge while applying a three-bit sequence, most significant bit first. For example, 011 goes through B and E before returning to A. In C or E, hold CLK high and change X1 to check Z1 independently of the state change. Pull reset low between rising edges to check that the state holds until the next rising edge.

## External hardware

No external hardware is required for simulation.
