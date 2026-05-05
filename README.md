# LC-3 Subroutine Tester

An automatic test harness for LC-3 assembly language subroutines. This project includes a Python-based LC-3 emulator that loads and executes compiled `.obj` files to verify the correctness of arithmetic and utility subroutines.

## Features

- **LC-3 Emulator**: Fully functional 16-bit machine simulator with 8 registers and 64KB memory
- **Complete Instruction Set**: Implements all LC-3 opcodes including ADD, AND, NOT, LD, ST, LDR, STR, LEA, BR, JSR, JMP, TRAP, and more
- **Automatic Testing**: Comprehensive test suites for five different subroutines
- **Condition Code Management**: Proper handling of N (negative), Z (zero), and P (positive) flags

## Supported Subroutines

1. **Mul.obj** - Multiplication (R0 × R1 → R2)
2. **Div.obj** - Division (R0 ÷ R1 → R2 quotient, R3 remainder)
3. **Exp.obj** - Exponentiation (R0^R1 → R2)
4. **CheckPrime.obj** - Prime number checker (R0 → R2 boolean)
5. **CheckNextPrime.obj** - Next prime validator (R0, R1 → R3 boolean)

## Requirements

- Python 3.x
- Windows OS
- All 5 compiled `.obj` files in the same directory as the tester

## Installation & Usage

1. Ensure Python is installed on your system
2. Clone or download this repository
3. Place all 5 `.obj` files in the project directory:
   - `Mul.obj`
   - `Div.obj`
   - `Exp.obj`
   - `CheckPrime.obj`
   - `CheckNextPrime.obj`

4. Run the tester:
   ```bash
   python lc3_tester.py
   ```

The tester will automatically execute all test cases and display results for each subroutine.

## Test Cases

The tester includes comprehensive test suites:

- **MUL Tests (7 cases)**: Zero multiplication, positive/negative combinations
- **DIV Tests (8 cases)**: Standard division, division by zero handling, negative operands
- **EXP Tests (6 cases)**: Various exponents including zero and negative cases
- **CHECKPRIME Tests (6 cases)**: Prime and non-prime number validation
- **CHECKNEXTPRIME Tests (5 cases)**: Verification of next prime number logic

## How It Works

1. **Loading**: Reads the `.obj` files and loads them into emulated memory at their specified ORIG addresses
2. **Initialization**: Sets up registers with test input values and PC to the subroutine origin
3. **Execution**: Cycles through instructions until HALT is encountered or max cycles exceeded
4. **Verification**: Compares output registers against expected values using 16-bit signed comparison

## Technical Details

### Memory Layout
- Total Memory: 65,536 words (64 KB)
- PC Start: 0x3000
- Subroutine Origins:
  - MUL: 0x4000
  - DIV: 0x4064
  - EXP: 0x40C8
  - CHECKPRIME: 0x412C
  - CHECKNEXTPRIME: 0x4190

### Registers
- R0-R7: General purpose/return values
- PC: Program counter
- PSR: Program status register (condition codes)

## Notes

- This tester is designed for Windows only
- All `.obj` files must be in the same directory as `lc3_tester.py`
- The test cases include placeholder expected values that should be adjusted based on your actual implementation
- The emulator enforces a maximum of 10,000 execution cycles to prevent infinite loops

## License

This project is provided as-is for educational purposes.

