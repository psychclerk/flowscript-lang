REM arrays.bas - Array operations example

' One-dimensional array
DIM scores(5)
FOR i = 1 TO 5
    scores(i) = i * 10
NEXT i

PRINT "1D Array - Scores:"
FOR i = 1 TO 5
    PRINT "  scores("; i; ") ="; scores(i)
NEXT i

' Two-dimensional array (matrix)
DIM matrix(3, 3)
FOR row = 1 TO 3
    FOR col = 1 TO 3
        matrix(row, col) = row * col
    NEXT col
NEXT row

PRINT
PRINT "2D Array - Multiplication Table:"
FOR row = 1 TO 3
    FOR col = 1 TO 3
        PRINT "  "; matrix(row, col);
    NEXT col
    PRINT
NEXT row

' String array
DIM names$(3)
names$(1) = "Alice"
names$(2) = "Bob"
names$(3) = "Charlie"

PRINT
PRINT "String Array - Names:"
FOR i = 1 TO 3
    PRINT "  names$("; i; ") = "; names$(i)
NEXT i

' Array calculations
PRINT
PRINT "Array Calculations:"

sum = 0
FOR i = 1 TO 5
    sum = sum + scores(i)
NEXT i
PRINT "  Sum of scores ="; sum
PRINT "  Average ="; sum / 5

max = scores(1)
FOR i = 2 TO 5
    IF scores(i) > max THEN max = scores(i)
NEXT i
PRINT "  Maximum score ="; max

END
