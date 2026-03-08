REM functions.bas - User-defined functions and subroutines

' Function to calculate square
FUNCTION Square(x)
    Square = x * x
END FUNCTION

' Function to calculate factorial
FUNCTION Factorial(n)
    IF n <= 1 THEN
        Factorial = 1
    ELSE
        Factorial = n * Factorial(n - 1)
    END IF
END FUNCTION

' String function example
FUNCTION Greet$(name$)
    Greet$ = "Hello, " + name$ + "!"
END FUNCTION

' Subroutine example
SUB PrintMessage(msg$)
    PRINT "Message: " + msg$
END SUB

' Main code
PRINT "Math Functions:"
PRINT "  5 squared ="; Square(5)
PRINT "  6 squared ="; Square(6)
PRINT "  5! ="; Factorial(5)
PRINT "  7! ="; Factorial(7)

PRINT
PRINT "String Functions:"
greeting$ = Greet$("World")
PRINT "  "; greeting$
greeting$ = Greet$("Liberty BASIC")
PRINT "  "; greeting$

PRINT
PRINT "Subroutine Call:"
CALL PrintMessage("Hello from subroutine!")

' Using built-in functions
PRINT
PRINT "Built-in Functions:"
PRINT "  ABS(-5) ="; ABS(-5)
PRINT "  INT(3.7) ="; INT(3.7)
PRINT "  LEFT$(\"Hello\", 3) = "; LEFT$("Hello", 3)
PRINT "  RIGHT$(\"Hello\", 2) = "; RIGHT$("Hello", 2)
PRINT "  MID$(\"Hello\", 2, 2) = "; MID$("Hello", 2, 2)
PRINT "  LEN(\"Hello\") ="; LEN("Hello")

END
