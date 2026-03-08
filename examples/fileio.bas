REM fileio.bas - File I/O demonstration

' Write to file
PRINT "Creating data file..."
OPEN "test_data.txt" FOR OUTPUT AS #1
PRINT #1, "Line 1: Hello, World!"
PRINT #1, "Line 2: Liberty BASIC"
PRINT #1, "Line 3: File I/O Example"
CLOSE #1

PRINT "File created successfully."
PRINT

' Read from file
PRINT "Reading from file:"
OPEN "test_data.txt" FOR INPUT AS #2
WHILE NOT EOF(2)
    LINE INPUT #2, line$
    PRINT "  "; line$
WEND
CLOSE #2

PRINT

' Append to file
PRINT "Appending to file..."
OPEN "test_data.txt" FOR APPEND AS #3
PRINT #3, "Line 4: Appended text"
CLOSE #3

PRINT "File appended."
PRINT

' Read entire file again
PRINT "Full file contents:"
OPEN "test_data.txt" FOR INPUT AS #4
WHILE NOT EOF(4)
    LINE INPUT #4, line$
    PRINT "  "; line$
WEND
CLOSE #4

PRINT
PRINT "File I/O operations complete."

END
