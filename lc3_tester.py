import sys
import struct
from typing import List, Dict

# --- LC-3 CONSTANTS ---
MEM_SIZE = 65536  # 2^16 memory locations
REG_COUNT = 8     # R0-R7

# Opcodes
OP_BR = 0x0
OP_ADD = 0x1
OP_LD = 0x2
OP_ST = 0x3
OP_JSR = 0x4   
OP_AND = 0x5
OP_LDR = 0x6
OP_STR = 0x7
OP_RTI = 0x8
OP_NOT = 0x9
OP_LDI = 0xA   
OP_STI = 0xB   
OP_JMP = 0xC
OP_RES = 0xD 
OP_LEA = 0xE
OP_TRAP = 0xF

# Condition Codes
FL_POS = 1 << 0  
FL_ZRO = 1 << 1  
FL_NEG = 1 << 2  

# --- LC-3 ROUTINE ORIGINS ---
MAIN_ORIGIN = 0x3000
MUL_ORIGIN = 0x4000
DIV_ORIGIN = 0x4064
EXP_ORIGIN = 0x40C8
CHECKPRIME_ORIGIN = 0x412C
CHECKNEXTPRIME_ORIGIN = 0x4190
GETNUM_ORIGIN = 0x41F4
PRINTNUM_ORIGIN = 0x4320
CALCULATOR_ORIGIN = 0x4384
DUMMY_RETURN_ADDR = 0x5000

class LC3Emulator:
    """An LC-3 machine simulator with I/O support for Main program testing."""
    def __init__(self):
        self.memory = [0] * MEM_SIZE
        self.registers = [0] * REG_COUNT
        self.pc = MAIN_ORIGIN
        self.psr = FL_ZRO 
        self.running = True
        
        # I/O Simulation
        self.input_buffer = ""
        self.input_ptr = 0
        self.output_buffer = ""

    def update_flags(self, register_index):
        val = self.registers[register_index] & 0xFFFF 
        self.psr = 0
        if val == 0:
            self.psr = FL_ZRO
        elif (val >> 15) & 0x1: 
            self.psr = FL_NEG
        else:
            self.psr = FL_POS

    def sext(self, value, num_bits):
        if (value >> (num_bits - 1)) & 0x1:
            mask = (1 << num_bits) - 1
            return (value & mask) | (~mask & 0xFFFF)
        else:
            return value & ((1 << 16) - 1)

    def load_obj_files(self, filepaths: List[str]):
        total_words = 0
        for filepath in filepaths:
            try:
                with open(filepath, 'rb') as f:
                    origin_bytes = f.read(2)
                    if not origin_bytes: continue
                    origin = struct.unpack('>H', origin_bytes)[0]
                    addr = origin
                    while True:
                        word_bytes = f.read(2)
                        if not word_bytes: break
                        self.memory[addr] = struct.unpack('>H', word_bytes)[0]
                        addr += 1
                        total_words += 1
            except FileNotFoundError:
                print(f"Error: '{filepath}' not found.")
                return False
        return True

    def execute_instruction(self):
        if self.pc >= MEM_SIZE:
            self.running = False
            return
            
        instruction = self.memory[self.pc]
        opcode = (instruction >> 12) & 0xF
        self.pc = (self.pc + 1) & 0xFFFF

        if opcode == OP_ADD:
            dr = (instruction >> 9) & 0x7
            sr1 = (instruction >> 6) & 0x7
            if (instruction >> 5) & 0x1:
                result = self.registers[sr1] + self.sext(instruction & 0x1F, 5)
            else:
                result = self.registers[sr1] + self.registers[instruction & 0x7]
            self.registers[dr] = result & 0xFFFF
            self.update_flags(dr)
        elif opcode == OP_AND:
            dr = (instruction >> 9) & 0x7
            sr1 = (instruction >> 6) & 0x7
            if (instruction >> 5) & 0x1:
                result = self.registers[sr1] & self.sext(instruction & 0x1F, 5)
            else:
                result = self.registers[sr1] & self.registers[instruction & 0x7]
            self.registers[dr] = result & 0xFFFF
            self.update_flags(dr)
        elif opcode == OP_NOT:
            dr = (instruction >> 9) & 0x7
            sr = (instruction >> 6) & 0x7
            self.registers[dr] = (~self.registers[sr]) & 0xFFFF
            self.update_flags(dr)
        elif opcode == OP_LD:
            dr = (instruction >> 9) & 0x7
            addr = (self.pc + self.sext(instruction & 0x1FF, 9)) & 0xFFFF
            self.registers[dr] = self.memory[addr]
            self.update_flags(dr)
        elif opcode == OP_ST:
            sr = (instruction >> 9) & 0x7
            addr = (self.pc + self.sext(instruction & 0x1FF, 9)) & 0xFFFF
            self.memory[addr] = self.registers[sr]
        elif opcode == OP_LDI:
            dr = (instruction >> 9) & 0x7
            ptr = (self.pc + self.sext(instruction & 0x1FF, 9)) & 0xFFFF
            self.registers[dr] = self.memory[self.memory[ptr] & 0xFFFF]
            self.update_flags(dr)
        elif opcode == OP_STI:
            sr = (instruction >> 9) & 0x7
            ptr = (self.pc + self.sext(instruction & 0x1FF, 9)) & 0xFFFF
            self.memory[self.memory[ptr] & 0xFFFF] = self.registers[sr]
        elif opcode == OP_LDR:
            dr = (instruction >> 9) & 0x7
            base = (instruction >> 6) & 0x7
            addr = (self.registers[base] + self.sext(instruction & 0x3F, 6)) & 0xFFFF
            self.registers[dr] = self.memory[addr]
            self.update_flags(dr)
        elif opcode == OP_STR:
            sr = (instruction >> 9) & 0x7
            base = (instruction >> 6) & 0x7
            addr = (self.registers[base] + self.sext(instruction & 0x3F, 6)) & 0xFFFF
            self.memory[addr] = self.registers[sr]
        elif opcode == OP_LEA:
            dr = (instruction >> 9) & 0x7
            self.registers[dr] = (self.pc + self.sext(instruction & 0x1FF, 9)) & 0xFFFF
            self.update_flags(dr)
        elif opcode == OP_BR:
            cond = (instruction >> 9) & 0x7
            if cond & self.psr:
                self.pc = (self.pc + self.sext(instruction & 0x1FF, 9)) & 0xFFFF
        elif opcode == OP_JSR:
            self.registers[7] = self.pc
            if (instruction >> 11) & 0x1:
                self.pc = (self.pc + self.sext(instruction & 0x7FF, 11)) & 0xFFFF
            else:
                self.pc = self.registers[(instruction >> 6) & 0x7]
        elif opcode == OP_JMP:
            self.pc = self.registers[(instruction >> 6) & 0x7]
        elif opcode == OP_TRAP:
            vector = instruction & 0xFF
            self.registers[7] = self.pc
            if vector == 0x20: # GETC
                if self.input_ptr < len(self.input_buffer):
                    char = self.input_buffer[self.input_ptr]
                    self.registers[0] = ord(char)
                    self.input_ptr += 1
                else:
                    self.registers[0] = 0 
            elif vector == 0x21: # OUT
                self.output_buffer += chr(self.registers[0] & 0xFF)
            elif vector == 0x22: # PUTS
                addr = self.registers[0]
                while addr < MEM_SIZE and self.memory[addr] != 0:
                    self.output_buffer += chr(self.memory[addr] & 0xFF)
                    addr += 1
            elif vector == 0x25: # HALT
                self.running = False
        else:
            self.running = False

    def run(self, max_cycles=300000):
        cycles = 0
        while self.running and cycles < max_cycles:
            self.execute_instruction()
            cycles += 1
        return self.output_buffer

# --- TEST HARNESS ---

def run_integration_test(test_name: str, inputs: List[str], expected_output: str):
    """
    Runs an integration test simulating multiple failed attempts 
    and then verifying the final arithmetic output.
    """
    files = [
        "Main.obj", "Mul.obj", "Div.obj", "Exp.obj", 
        "CheckPrime.obj", "CheckNextPrime.obj", 
        "GetNum.obj", "PrintNum.obj", "Calculator.obj"
    ]
    
    # Create the raw keyboard input string from the list of inputs
    keyboard_input = "\n".join(inputs) + "\n"
    
    emu = LC3Emulator()
    if not emu.load_obj_files(files):
        print(f"❌ Could not load object files for {test_name}")
        return
        
    emu.input_buffer = keyboard_input
    print(f"\n" + "="*50)
    print(f"RUNNING INTEGRATION TEST: {test_name}")
    print("="*50)
    
    output = emu.run()
    
    # Summary of Failed Inputs and Final Result
    print("\n--- TEST INPUTS SUMMARY ---")
    for i, inp in enumerate(inputs):
        print(f"Attempt {i+1}: '{inp}'")
    
    print("\n--- EXPECTED FINAL OUTPUT ---")
    print(expected_output)
    
    print("\n--- CAPTURED PROGRAM OUTPUT ---")
    print(output)
    
    # Verification
    if expected_output in output:
        print("\n✅ TEST PASSED: Expected arithmetic result found in output.")
    else:
        print("\n❌ TEST FAILED: Result not found in captured output.")

if __name__ == "__main__":
    # --- 5 Integration Tests as requested ---
    # Each test has 2 failures for Number A, 2 failures for Number B, and then the Op.
    
    # Test 1: Addition (+)
    run_integration_test(
        "Complex Addition Test",
        ["40000", "notANum", "12", "99999", "failAgain", "8", "+"],
        "12+8=20"
    )
    
    # Test 2: Subtraction (-)
    run_integration_test(
        "Complex Subtraction Test",
        ["-50000", "invalid", "80", "65536", "bad_data", "30", "-"],
        "80-30=50"
    )
    
    # Test 3: Multiplication (*)
    run_integration_test(
        "Complex Multiplication Test",
        ["98765", "charsOnly", "7", "44444", "no_num", "9", "*"],
        "7*9=63"
    )
    
    # Test 4: Division (/)
    run_integration_test(
        "Complex Division Test",
        ["77777", "hello", "100", "32768", "world", "5", "/"],
        "100/5=20"
    )
    
    # Test 5: Exponentiation (^)
    run_integration_test(
        "Complex Exponentiation Test",
        ["55555", "??", "3", "100000", "!!", "4", "^"],
        "3^4=81"
    )