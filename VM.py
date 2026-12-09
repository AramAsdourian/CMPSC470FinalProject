################################################################################
# Team members: Aram Asdourian, Matthew Wybranski
# Virtual Machine development lead: Matthew Wybranski
# Date: 12/9/2026
# Description:
# implements the virtual machine for the calc language, executes the generated
# stack machine instructions
################################################################################

def run(code, mem = None, trace=True):
    # mem is the variable memory (slot -> value), the REPL passes the same dictionary every line so variables survive
    if mem is None:
        mem = {}
    stack, pc = [], 0
    while True:
        op, arg, line = code[pc]
        pc += 1
        if op == "PUSH":
            stack.append(arg)
        elif op == "LOAD":
            stack.append(mem[arg])
        elif op == "STORE":
            mem[arg] = stack.pop()
        elif op == "I2F":
            stack.append(float(stack.pop()))
        elif op == "POP":
            stack.pop()
        elif op in ("ADD", "SUB", "MUL", "DIV"):
            b = stack.pop()  # top of stack is the right operand
            a = stack.pop()
            if op == "ADD":
                stack.append(a + b)
            elif op == "SUB":
                stack.append(a - b)
            elif op == "MUL":
                stack.append(a * b)
            else:
                if b == 0:
                    raise ZeroDivisionError("RUNTIME ERROR on line " + str(line) + ": division by zero")
                if type(a) == int and type(b) == int:
                    stack.append(a // b)
                else:
                    stack.append(a / b)
        elif op == "PRINT":
            print(f" >>> OUTPUT: {stack.pop()}")
        elif op == "HALT":
            break
        if trace:
            shown = "" if arg is None else str(arg)
            print(f"{pc - 1:>3} {op:<6}{shown:<4} stack = {str(stack):<12} memory = {mem}")