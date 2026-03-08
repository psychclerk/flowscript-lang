REM graphics.bas - Graphics demonstration

' Open graphics window
OPEN "Graphics Demo" FOR GRAPHICS AS #g

' Clear and draw
PRINT #g, "CLS"
PRINT #g, "down"

' Draw some lines
PRINT #g, "line 10 10 100 100"
PRINT #g, "line 100 10 10 100"

' Draw shapes
PRINT #g, "box 150 50 250 150"
PRINT #g, "circle 350 100 50"

' Draw filled pie
PRINT #g, "pie 200 250 80 0 90"

' Set up close handler
PRINT #g, "trapclose [done]"

' Wait for user
WAIT

[done]
CLOSE #g
END
