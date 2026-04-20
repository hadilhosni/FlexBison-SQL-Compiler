@echo off
REM Build script for SQL compiler on Windows with MinGW
REM Requires: flex, bison, gcc (e.g., from MinGW or WSL)
REM Install MinGW: winget install mingw openllama.npp

setlocal enabledelayedexpansion

cd /d "%~dp0" || exit /b 1

echo Building SQL Compiler...
echo.

REM Check if flex is available
where flex >nul 2>&1
if errorlevel 1 (
    echo Error: flex not found. Install MinGW or WSL.
    echo Run: winget install mingw
    exit /b 1
)

REM Check if bison is available
where bison >nul 2>&1
if errorlevel 1 (
    echo Error: bison not found. Install MinGW or WSL.
    exit /b 1
)

REM Check if gcc is available
where gcc >nul 2>&1
if errorlevel 1 (
    echo Error: gcc not found. Install MinGW or WSL.
    exit /b 1
)

echo. && echo Step 1: Generating lexer from sql.l...
flex -o lex.yy.c sql.l
if errorlevel 1 (
    echo Error: Flex failed
    exit /b 1
)
echo OK

echo. && echo Step 2: Generating parser from sql.y...
bison -d sql.y
if errorlevel 1 (
    echo Error: Bison failed
    exit /b 1
)
echo OK

echo. && echo Step 3: Compiling with GCC...
gcc -o sql_compiler.exe lex.yy.c sql.tab.c main.c -lm 2>&1
if errorlevel 1 (
    echo Error: Compilation failed
    exit /b 1
)
echo OK

echo.
echo Build successful: sql_compiler.exe
echo.
echo Test command: .\sql_compiler.exe "SELECT * FROM users WHERE id = 1;"
exit /b 0
