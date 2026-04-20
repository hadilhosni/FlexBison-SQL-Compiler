#!/bin/bash

# Build script for SQL compiler on Linux/Mac
# Requires: flex, bison, gcc
# Install on Ubuntu: sudo apt-get install flex bison gcc
# Install on macOS: brew install flex bison gcc

set -e

cd "$(dirname "$0")" || exit 1

echo "Building SQL Compiler..."
echo

# Check dependencies
if ! command -v flex &> /dev/null; then
    echo "Error: flex not found."
    echo "Install with: sudo apt-get install flex (Ubuntu) or brew install flex (macOS)"
    exit 1
fi

if ! command -v bison &> /dev/null; then
    echo "Error: bison not found."
    echo "Install with: sudo apt-get install bison (Ubuntu) or brew install bison (macOS)"
    exit 1
fi

if ! command -v gcc &> /dev/null; then
    echo "Error: gcc not found."
    echo "Install with: sudo apt-get install build-essential (Ubuntu) or brew install gcc (macOS)"
    exit 1
fi

echo "Step 1: Generating lexer from sql.l..."
flex -o lex.yy.c sql.l
echo "OK"

echo "Step 2: Generating parser from sql.y..."
bison -d sql.y
echo "OK"

echo "Step 3: Compiling with GCC..."
gcc -o sql_compiler lex.yy.c sql.tab.c main.c -lm
echo "OK"

echo
echo "Build successful: sql_compiler"
echo
echo "Test command: ./sql_compiler \"SELECT * FROM users WHERE id = 1;\""
exit 0
