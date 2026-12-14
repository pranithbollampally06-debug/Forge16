; Computes the eighth Fibonacci step using a loop and the zero flag.
LI R0, 0
LI R1, 1
LI R2, 1
LI R5, 0
LI R3, 8
LOOP:
ADD R4, R0, R1
ADD R0, R1, R5
ADD R1, R4, R5
SUB R3, R3, R2
BNE LOOP
OUT 0, R0
HALT
