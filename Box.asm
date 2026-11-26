// Box.asm  -  Nand to Tetris Capstone
// Roll no: 173   K = 73
// Box: starts at row 73, 20 rows tall, 32 pixels wide (2 words), from left edge.
// Start address = SCREEN + 32*73 = 16384 + 2336 = 18720
// While any key is pressed -> black box. Key released -> box disappears.

(LOOP)
    @KBD
    D=M
    @BLACK
    D;JNE           // key pressed -> go to BLACK
    @color
    M=0             // no key -> white
    @DRAW
    0;JMP
(BLACK)
    @color
    M=-1            // key pressed -> black (all 16 bits = 1)

(DRAW)
    @18720          // SCREEN + 32*73
    D=A
    @addr
    M=D             // addr = first word of row 73
    @20
    D=A
    @rows
    M=D             // rows = 20

(ROWLOOP)
    @color
    D=M
    @addr
    A=M
    M=D             // word 0 of this row (pixels 0-15)
    A=A+1
    M=D             // word 1 of this row (pixels 16-31)
    @32
    D=A
    @addr
    M=D+M           // addr = start of next row
    @rows
    M=M-1
    D=M
    @ROWLOOP
    D;JGT           // repeat until 20 rows done
    @LOOP
    0;JMP           // check keyboard again
