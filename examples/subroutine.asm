; Add two registers inside a subroutine.
LI R0, 7
LI R1, 8
CALL ADD_NUMBERS
OUT 0, R2
HALT

ADD_NUMBERS:
ADD R2, R0, R1
RET
