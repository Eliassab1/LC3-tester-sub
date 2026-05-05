import sys
import struct
from typing import List, Dict

# --- LC-3 CONSTANTS ---
MEM_SIZE = 65536  # 2^16 memory locations
REG_COUNT = 8     # R0-R7
PC_START = 0x3000 # Default starting address (used if none are loaded)

# Opcodes (first 4 bits of instruction)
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

# Condition Codes (PSR[2:0])
FL_POS = 1 << 0  # P
FL_ZRO = 1 << 1  # Z
FL_NEG = 1 << 2  # N

# --- LC-3 ROUTINE ORIGINS ---
# These must match the .ORIG address used when assembling your files.
MUL_ORIGIN = 0x4000
DIV_ORIGIN = 0x4064
EXP_ORIGIN = 0x40C8
CHECKPRIME_ORIGIN = 0x412C
CHECKNEXTPRIME_ORIGIN = 0x4190
NEWSUB1_ORIGIN = 0x41F4
NEWSUB2_ORIGIN = 0x4258
DUMMY_RETURN_ADDR = 0x5000 # The address R7 is set to before testing

# --- LC-3 EMULATOR CLASS ---
class LC3Emulator:
    """A basic LC-3 machine simulator capable of loading and executing .obj files."""
    def __init__(self):
        # Memory array (64K words)
        self.memory = [0] * MEM_SIZE
        # Registers (R0-R7, PC, PSR)
        self.registers = [0] * REG_COUNT
        self.pc = PC_START
        self.psr = FL_ZRO # Program Status Register (initial state: Z flag set)
        self.running = True

    def update_flags(self, register_index):
        """Sets the N, Z, and P condition codes based on the value in the given register."""
        # Value must be treated as a 16-bit signed integer for flag calculation
        val = self.registers[register_index] & 0xFFFF 
        
        self.psr = 0
        if val == 0:
            self.psr = FL_ZRO
        elif (val >> 15) & 0x1: # Check the sign bit (bit 15)
            self.psr = FL_NEG
        else:
            self.psr = FL_POS

    def sext(self, value, num_bits):
        """Sign extend the value from num_bits to 16 bits."""
        if (value >> (num_bits - 1)) & 0x1:
            # It's a negative number, sign extend by filling 1s to the left
            mask = (1 << num_bits) - 1
            return (value & mask) | (~mask & 0xFFFF)
        else:
            # Positive number, no action needed beyond masking
            return value & ((1 << 16) - 1) # Ensure result is 16-bit

    def load_obj_files(self, filepaths: List[str]):
        """
        Loads a list of LC-3 .obj files into memory, respecting each file's ORIG address.
        """
        total_words = 0
        for filepath in filepaths:
            try:
                with open(filepath, 'rb') as f:
                    # Read the Origin Address (2 bytes, Big Endian, unsigned short)
                    origin_bytes = f.read(2)
                    if len(origin_bytes) < 2:
                        print(f"Error loading {filepath}: File is too short to read ORIG address.")
                        continue
                    
                    origin = struct.unpack('>H', origin_bytes)[0]
                    
                    if total_words == 0:
                        print(f"--- Loading LC-3 Subroutine Object Files ---")
                    
                    print(f"Loading {filepath} starting at x{origin:04X}...")

                    addr = origin
                    file_words = 0
                    while True:
                        code_word_bytes = f.read(2)
                        if not code_word_bytes:
                            break # End of file
                        
                        word = struct.unpack('>H', code_word_bytes)[0]
                        
                        if addr >= MEM_SIZE:
                            print(f"Warning: Code from {filepath} extends past memory limit (x{MEM_SIZE:04X}). Stopping load.")
                            break

                        self.memory[addr] = word
                        addr += 1
                        file_words += 1
                    
                    print(f"  -> Loaded {file_words} words.")
                    total_words += file_words

            except FileNotFoundError:
                print(f"Error: Object file '{filepath}' not found. Ensure your compiled .obj files are in this folder.")
                return False
            except struct.error as e:
                print(f"Error reading file structure for {filepath}: {e}")
                return False
            except Exception as e:
                print(f"An unexpected error occurred during file loading of {filepath}: {e}")
                return False
                
        print(f"Successfully loaded a total of {total_words} words from {len(filepaths)} file(s).")
        return True

    def execute_instruction(self):
        """Fetches, decodes, and executes the instruction at PC."""
        if self.pc >= MEM_SIZE:
            print(f"HALT: Program Counter overflowed (x{self.pc:04X}).")
            self.running = False
            return
            
        instruction = self.memory[self.pc]
        opcode = (instruction >> 12) & 0xF
        self.pc = (self.pc + 1) & 0xFFFF # Increment PC

        # --- DECODE AND EXECUTE (Full implementations below) ---
        
        if opcode == OP_ADD:
            dr = (instruction >> 9) & 0x7
            sr1 = (instruction >> 6) & 0x7
            imm_flag = (instruction >> 5) & 0x1
            if imm_flag:
                imm5 = self.sext(instruction & 0x1F, 5)
                result = self.registers[sr1] + imm5
            else:
                sr2 = instruction & 0x7
                result = self.registers[sr1] + self.registers[sr2]
            self.registers[dr] = result & 0xFFFF
            self.update_flags(dr)
        elif opcode == OP_AND:
            dr = (instruction >> 9) & 0x7
            sr1 = (instruction >> 6) & 0x7
            imm_flag = (instruction >> 5) & 0x1
            if imm_flag:
                imm5 = self.sext(instruction & 0x1F, 5)
                result = self.registers[sr1] & imm5
            else:
                sr2 = instruction & 0x7
                result = self.registers[sr1] & self.registers[sr2]
            self.registers[dr] = result & 0xFFFF
            self.update_flags(dr)
        elif opcode == OP_NOT:
            dr = (instruction >> 9) & 0x7
            sr = (instruction >> 6) & 0x7
            self.registers[dr] = (~self.registers[sr]) & 0xFFFF
            self.update_flags(dr)
        elif opcode == OP_LD:
            dr = (instruction >> 9) & 0x7
            pc_offset9 = self.sext(instruction & 0x1FF, 9)
            address = (self.pc + pc_offset9) & 0xFFFF
            self.registers[dr] = self.memory[address] & 0xFFFF
            self.update_flags(dr)
        elif opcode == OP_ST:
            sr = (instruction >> 9) & 0x7
            pc_offset9 = self.sext(instruction & 0x1FF, 9)
            address = (self.pc + pc_offset9) & 0xFFFF
            self.memory[address] = self.registers[sr] & 0xFFFF
        elif opcode == OP_LDI:
            dr = (instruction >> 9) & 0x7
            pc_offset9 = self.sext(instruction & 0x1FF, 9)
            pointer_addr = (self.pc + pc_offset9) & 0xFFFF
            data_addr = self.memory[pointer_addr]
            self.registers[dr] = self.memory[data_addr] & 0xFFFF
            self.update_flags(dr)
        elif opcode == OP_STI:
            sr = (instruction >> 9) & 0x7
            pc_offset9 = self.sext(instruction & 0x1FF, 9)
            pointer_addr = (self.pc + pc_offset9) & 0xFFFF
            data_addr = self.memory[pointer_addr]
            self.memory[data_addr] = self.registers[sr] & 0xFFFF
        elif opcode == OP_LDR:
            dr = (instruction >> 9) & 0x7
            base_r = (instruction >> 6) & 0x7
            offset6 = self.sext(instruction & 0x3F, 6)
            address = (self.registers[base_r] + offset6) & 0xFFFF
            self.registers[dr] = self.memory[address] & 0xFFFF
            self.update_flags(dr)
        elif opcode == OP_STR:
            sr = (instruction >> 9) & 0x7
            base_r = (instruction >> 6) & 0x7
            offset6 = self.sext(instruction & 0x3F, 6)
            address = (self.registers[base_r] + offset6) & 0xFFFF
            self.memory[address] = self.registers[sr] & 0xFFFF
        elif opcode == OP_LEA:
            dr = (instruction >> 9) & 0x7
            pc_offset9 = self.sext(instruction & 0x1FF, 9)
            address = (self.pc + pc_offset9) & 0xFFFF
            self.registers[dr] = address
            self.update_flags(dr)
        elif opcode == OP_BR:
            n = (instruction >> 11) & 0x1
            z = (instruction >> 10) & 0x1
            p = (instruction >> 9) & 0x1
            pc_offset9 = self.sext(instruction & 0x1FF, 9)
            branch_condition = (n and (self.psr & FL_NEG)) or \
                               (z and (self.psr & FL_ZRO)) or \
                               (p and (self.psr & FL_POS))
            if branch_condition:
                self.pc = (self.pc + pc_offset9) & 0xFFFF
        elif opcode == OP_JSR:
            long_flag = (instruction >> 11) & 0x1
            self.registers[7] = self.pc
            if long_flag: 
                pc_offset11 = self.sext(instruction & 0x7FF, 11)
                self.pc = (self.pc + pc_offset11) & 0xFFFF
            else: 
                base_r = (instruction >> 6) & 0x7
                self.pc = self.registers[base_r] & 0xFFFF
        elif opcode == OP_JMP:
            base_r = (instruction >> 6) & 0x7
            self.pc = self.registers[base_r] & 0xFFFF
        elif opcode == OP_TRAP:
            trap_vector = instruction & 0xFF
            self.registers[7] = self.pc
            if trap_vector == 0x25:
                print(f"\n--- TRAP x25 (HALT) Executed at x{self.pc-1:04X} ---")
                self.running = False
            else:
                print(f"Warning: Unknown TRAP x{trap_vector:02X} encountered. HALTING.")
                self.running = False
        else:
            print(f"Error: Unimplemented opcode x{opcode:X} at address x{self.pc-1:04X}. HALTING.")
            self.running = False


    def run_simulation(self, max_cycles=10000): 
        """Runs the execution cycle for a maximum number of cycles."""
        cycle_count = 0
        while self.running and cycle_count < max_cycles:
            self.execute_instruction()
            cycle_count += 1

        if self.running:
            print(f"\nSimulation exceeded max cycles ({max_cycles}). Program likely looping.")
        
        print("\n--- FINAL MACHINE STATE (TEST RESULT) ---")
        print(f"Cycles run: {cycle_count}")
        print(f"Program Halted: {not self.running}")
        print(f"Final PC: x{self.pc:04X}")
        print("Registers:")
        for i in range(REG_COUNT):
            print(f"  R{i}: x{self.registers[i]:04X} ({self.registers[i]:d})")
            
        return {
            'registers': self.registers,
            'pc': self.pc,
            'cycles': cycle_count,
            'halted': not self.running
        }

# --- TEST HARNESS ---

def run_subroutine_test(test_id: float, target_file: str, target_origin: int, initial_registers: Dict[int, int], expected_registers: Dict[int, int]):
    """
    A test harness for subroutines. It checks only the output register values, 
    ignoring the return address/control flow for the final PASS/FAIL status.
    """
    # List of all files to load
    all_files = [
        "Mul.obj", "Div.obj", "Exp.obj", 
        "CheckPrime.obj", "CheckNextPrime.obj",
        "NewSub1.obj", "NewSub2.obj"
    ]
    
    if target_file not in all_files:
        print(f"Error: Target file {target_file} not configured in all_files list.")
        return False
        
    print(f"\n==============================================")
    print(f"TEST {test_id:.1f}: {target_file} (Origin x{target_origin:04X})")
    print(f"==============================================")
    
    emulator = LC3Emulator()
    if not emulator.load_obj_files(all_files):
        return False

    # 1. Setup Initial Register Inputs
    for reg_index, value in initial_registers.items():
        if 0 <= reg_index <= 7:
            emulator.registers[reg_index] = value
            
    # 2. Setup PC (Program Counter) to start the routine
    emulator.pc = target_origin
    
    # 3. Setup R7 (Return Address) to a safe location
    emulator.registers[7] = DUMMY_RETURN_ADDR
    
    # Displaying R0 and R1 as they are the primary inputs for all routines
    print(f"Initial Register State: R0={emulator.registers[0]}, R1={emulator.registers[1]}")
    print(f"PC set to x{emulator.pc:04X}, R7 (Return Address) set to x{emulator.registers[7]:04X}")

    # Run the program
    results = emulator.run_simulation()
    
    # 4. Verify Expected Outputs (ONLY DATA CHECK)
    test_passed = True
    print("\n--- ASSERTION ---")
    
    for reg_index, expected_value in expected_registers.items():
        actual_value = results['registers'][reg_index]
        
        print(f"R{reg_index}: Expected x{expected_value & 0xFFFF:04X} ({expected_value}), Actual x{actual_value & 0xFFFF:04X} ({actual_value})")
        
        # Use 16-bit signed comparison (since Python integers handle size dynamically)
        if (actual_value & 0xFFFF) != (expected_value & 0xFFFF):
            test_passed = False

    # The result of the PC is now explicitly ignored for PASS/FAIL status.
    if test_passed:
        print("\n✅ TEST PASSED: All output registers match expected values.")
    else:
        print("\n❌ TEST FAILED: Output register mismatch.")

    return test_passed


if __name__ == "__main__":
    # ------------------------------------------------------------------------------------
    # IMPORTANT: PLACE YOUR 5 COMPILED .OBJ FILES IN THIS FOLDER BEFORE RUNNING THE TESTS.
    # ------------------------------------------------------------------------------------
    
    print("WARNING: THE EXPECTED OUTPUTS BELOW ARE PLACEHOLDERS. ADJUST THEM FOR YOUR REAL CODE.")

    # --- TEST CASES FOR MUL (R0 * R1 -> R2) ---
    mul_tests = [
        # (R0_in, R1_in, R2_expected)
        (-10, 0, 0),        # Test 1.1: Negative * Zero
        (0, 10, 0),         # Test 1.2: Zero * Positive
        (0, 0, 0),          # Test 1.3: Zero * Zero
        (1, 13, 13),        # Test 1.4: Simple Positive
        (-10, -5, 50),      # Test 1.5: Negative * Negative = Positive
        (-10, 5, -50),      # Test 1.6: Negative * Positive = Negative
        (5, -5, -25),       # Test 1.7: Positive * Negative = Negative
    ]
    
    test_counter = 1.0
    for r0_in, r1_in, r2_out in mul_tests:
        test_id = int(test_counter * 10) / 10 # Formatting for 1.1, 1.2, etc.
        
        run_subroutine_test(
            test_id=test_id,
            target_file="Mul.obj",
            target_origin=MUL_ORIGIN,
            initial_registers={
                0: r0_in, 
                1: r1_in, 
            },
            expected_registers={
                2: r2_out # Output is in R2
            }
        )
        test_counter += 0.1
    
    # ------------------------------------------------------------------
    # --- TEST CASES FOR DIV (R0/R1 -> R2 (Quotient), R3 (Remainder)) ---
    # ------------------------------------------------------------------
    div_tests = [
        # (R0_dividend, R1_divisor, R2_quotient, R3_remainder)
        (10, 1, 10, 0),         # Test 2.1: Simple, full quotient
        (10, 3, 3, 1),          # Test 2.2: Simple, with remainder
        (-11, 11, -1, 0),       # Test 2.3: Negative dividend / Positive divisor
        (22, -2, -11, 0),       # Test 2.4: Positive dividend / Negative divisor
        (13, 0, -1, -1),        # Test 2.5: Division by Zero (Expected Error Code)
        (-110, 3, -36, 2),        # Test 2.6: Negative dividend / Positive divisor (Expected Error Code/Specific Rule)
        (0, 20, 0, 0),          # Test 2.7: Zero / Positive
        (0, -20, 0, 0),         # Test 2.8: Zero / Negative
    ]
    
    test_counter = 2.1
    for r0_in, r1_in, r2_out, r3_out in div_tests:
        test_id = int(test_counter * 10) / 10 
        
        run_subroutine_test(
            test_id=test_id,
            target_file="Div.obj",
            target_origin=DIV_ORIGIN,
            initial_registers={
                0: r0_in, 
                1: r1_in, 
            },
            expected_registers={
                2: r2_out, # Quotient in R2
                3: r3_out  # Remainder in R3
            }
        )
        test_counter += 0.1

    # ------------------------------------------------------------------
    # --- TEST CASES FOR EXP (R0^R1 -> R2) ---
    # ------------------------------------------------------------------
    exp_tests = [
        # (R0_base, R1_exp, R2_expected)
        (2, 3, 8),          # Test 3.1: 2^3 = 8
        (2, -5, -1),        # Test 3.2: Negative exponent (Error/Specific Rule)
        (100, 0, 1),        # Test 3.3: Base^0 = 1
        (3, 3, 27),         # Test 3.4: 3^3 = 27
        (3, 2, 9),          # Test 3.5: 3^2 = 9
        (-10, -2, -1),      # Test 3.6: Negative base, negative exp (Error/Specific Rule)
    ]

    test_counter = 3.1
    for r0_in, r1_in, r2_out in exp_tests:
        test_id = int(test_counter * 10) / 10
        
        run_subroutine_test(
            test_id=test_id,
            target_file="Exp.obj",
            target_origin=EXP_ORIGIN,
            initial_registers={
                0: r0_in,
                1: r1_in,
            },
            expected_registers={
                2: r2_out # Output is in R2
            }
        )
        test_counter += 0.1

    # ------------------------------------------------------------------
    # --- TEST CASES FOR CHECKPRIME (R0 -> R2 (Boolean)) ---
    # ------------------------------------------------------------------
    checkprime_tests = [
        # (R0_in, R2_expected)
        (1, 0),         # Test 4.1: 1 (Not prime)
        (0, 0),         # Test 4.2: 0 (Not prime)
        (3, 1),         # Test 4.3: 2 (Prime)
        (6, 0),         # Test 4.4: 6 (Not prime)
        (7, 1),         # Test 4.5: 7 (Prime)
        (17, 1),        # Test 4.6: 17 (Prime)
    ]
    
    test_counter = 4.1
    for r0_in, r2_out in checkprime_tests:
        test_id = int(test_counter * 10) / 10
        
        run_subroutine_test(
            test_id=test_id,
            target_file="CheckPrime.obj",
            target_origin=CHECKPRIME_ORIGIN,
            initial_registers={
                0: r0_in, 
            },
            expected_registers={
                2: r2_out # Boolean result in R2
            }
        )
        test_counter += 0.1

    # ------------------------------------------------------------------
    # --- TEST CASES FOR CHECKNEXTPRIME (R0, R1 -> R3 (Boolean)) ---
    # R0 = lower/start value, R1 = test candidate.
    # Checks if R1 is the closest prime number strictly greater than R0.
    # ------------------------------------------------------------------
    checknextprime_tests = [
        # (R0_in, R1_in, R3_expected)
        (35, 37, 1),        # Test 5.1: Correct next prime (37 is next after 35)
        (37, 35, 1),        # Test 5.2: Symmetric check (R0, R1 are sorted internally by assembly)
        (1, 9, 0),          # Test 5.3: Next prime after 1 is 2, not 9
        (2, 5, 0),          # Test 5.4: Next prime after 2 is 3, not 5
        (11, 17, 0),        # Test 5.5: Next prime after 11 is 13, not 17
    ]
    
    test_counter = 5.1
    for r0_in, r1_in, r3_out in checknextprime_tests:
        test_id = int(test_counter * 10) / 10
        
        run_subroutine_test(
            test_id=test_id,
            target_file="CheckNextPrime.obj",
            target_origin=CHECKNEXTPRIME_ORIGIN,
            initial_registers={
                0: r0_in, 
                1: r1_in, 
            },
            expected_registers={
                3: r3_out # Boolean result in R3
            }
        )
        test_counter += 0.1

    # ------------------------------------------------------------------
    # --- TEST CASES FOR NEWSUB1 (Placeholder) ---
    # ------------------------------------------------------------------
    newsub1_tests = [
        # (R0_in, R1_in, R2_expected)
        (0, 0, 0),  # Placeholder test
    ]

    test_counter = 6.1
    for r0_in, r1_in, r2_out in newsub1_tests:
        test_id = int(test_counter * 10) / 10

        run_subroutine_test(
            test_id=test_id,
            target_file="NewSub1.obj",
            target_origin=NEWSUB1_ORIGIN,
            initial_registers={
                0: r0_in,
                1: r1_in,
            },
            expected_registers={
                2: r2_out # Output in R2
            }
        )
        test_counter += 0.1

    # ------------------------------------------------------------------
    # --- TEST CASES FOR NEWSUB2 (Placeholder) ---
    # ------------------------------------------------------------------
    newsub2_tests = [
        # (R0_in, R1_in, R2_expected)
        (0, 0, 0),  # Placeholder test
    ]

    test_counter = 7.1
    for r0_in, r1_in, r2_out in newsub2_tests:
        test_id = int(test_counter * 10) / 10

        run_subroutine_test(
            test_id=test_id,
            target_file="NewSub2.obj",
            target_origin=NEWSUB2_ORIGIN,
            initial_registers={
                0: r0_in,
                1: r1_in,
            },
            expected_registers={
                2: r2_out # Output in R2
            }
        )
        test_counter += 0.1



