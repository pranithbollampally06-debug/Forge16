; Reads three signed values, stores them in memory, and adds them in a subroutine.
IN R0, 0
ST R0, 200
IN R1, 0
ST R1, 201
IN R2, 0
ST R2, 202
CALL SUM_STORED
OUT 0, R3
HALT

SUM_STORED:
LD R0, 200
LD R1, 201
ADD R3, R0, R1
LD R2, 202
ADD R3, R3, R2
RET
