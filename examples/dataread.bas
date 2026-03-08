REM dataread.bas - DATA and READ statements example

' Define data
DATA 10, 20, 30, 40, 50
DATA "Alice", "Bob", "Charlie", "Diana", "Edward"

' Read numeric data
DIM numbers(5)
FOR i = 1 TO 5
    READ numbers(i)
NEXT i

' Read string data
DIM names$(5)
FOR i = 1 TO 5
    READ names$(i)
NEXT i

' Display data
PRINT "Numbers:"
FOR i = 1 TO 5
    PRINT "  "; numbers(i)
NEXT i

PRINT
PRINT "Names:"
FOR i = 1 TO 5
    PRINT "  "; names$(i)
NEXT i

' Demonstrate RESTORE
PRINT
PRINT "Reading data again after RESTORE:"
RESTORE

FOR i = 1 TO 3
    READ x
    PRINT "  Value:"; x
NEXT i

' Multiple DATA statements with labels
PRINT
PRINT "Mixed data types:"
DATA 3.14, "Pi", 2.71, "E"
READ piVal
READ piName$
READ eVal
READ eName$

PRINT "  "; piName$; " ="; piVal
PRINT "  "; eName$; " ="; eVal

END
