REM gui.bas - Simple GUI application example

' Open a window
OPEN "My Application" FOR WINDOW AS #win

' Add controls
STATICTEXT #win.lblName, "Enter your name:", 10, 10, 150, 20
TEXTBOX #win.txtName, 10, 35, 200, 25

STATICTEXT #win.lblResult, "", 10, 70, 280, 20

BUTTON #win.btnGreet, "Greet", [greetClicked], 10, 100, 80, 30
BUTTON #win.btnClear, "Clear", [clearClicked], 100, 100, 80, 30
BUTTON #win.btnExit, "Exit", [quit], 190, 100, 80, 30

' Set window close handler
PRINT #win, "trapclose [quit]"

' Enter event loop
WAIT

' Event handlers
[greetClicked]
INPUT #win.txtName, name$
IF name$ = "" THEN name$ = "Stranger"
PRINT #win.lblResult, "Hello, " + name$ + "!"
WAIT

[clearClicked]
PRINT #win.txtName, ""
PRINT #win.lblResult, ""
WAIT

[quit]
CLOSE #win
END
