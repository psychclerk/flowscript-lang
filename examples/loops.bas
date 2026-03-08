REM loops.bas - Demonstrates different loop types

' FOR loop
PRINT "FOR loop:"
FOR i = 1 TO 5
    PRINT "  i ="; i
NEXT i

PRINT

' WHILE loop
PRINT "WHILE loop:"
count = 0
WHILE count < 3
    count = count + 1
    PRINT "  count ="; count
WEND

PRINT

' DO WHILE loop
PRINT "DO WHILE loop:"
x = 1
DO WHILE x < 4
    PRINT "  x ="; x
    x = x + 1
LOOP

PRINT

' DO UNTIL loop
PRINT "DO UNTIL loop:"
y = 1
DO
    PRINT "  y ="; y
    y = y + 1
LOOP UNTIL y > 3

PRINT

' Nested loops
PRINT "Nested loops:"
FOR row = 1 TO 3
    FOR col = 1 TO 3
        PRINT "  ("; row; ","; col; ")";
    NEXT col
    PRINT
NEXT row

END
