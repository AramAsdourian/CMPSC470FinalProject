################################################################################
# Team members: Aram Asdourian, Matthew Wybranski
# Code Generator development lead: Matthew Wybranski
# Date: 11/30/2026
# Last update: 12/9/2026
# Description:
# implements the code generator for the calc language, walks the analyzed AST
# and returns a list of stack machine instructions for the VM
################################################################################
import ASTclass as AST

# bytecode schema, every instruction is a tuple (op, arg, line)
#   PUSH value   push a constant (int or float) onto the stack
#   LOAD slot    push the value stored in a variable slot
#   STORE slot   pop the top of the stack into a variable slot
#   ADD SUB MUL DIV   pop the right then the left, push the result
#   I2F          pop an int, push it back as a float (int to float promotion)
#   PRINT        pop the top of the stack and print it
#   POP          pop the top of the stack and throw it away
#   HALT         end of program
# ops that take no argument have an arg of None, line is the source line (0 for HALT)

# maps the operator symbol the parser stores to its instruction
OPERATIONS = {"+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV"}

class codeGenerator:
    def __init__(self, slotTypes=None, repl=False):
        # the instructions being built
        self.code = []

        # the type each slot currently holds (slot -> "INT" or "FLOAT"), needed to know when a variable was promoted
        # the REPL passes the same dictionary every line so types from earlier lines are remembered
        if slotTypes is None:
            self.slotTypes = {}
        else:
            self.slotTypes = slotTypes
        
        #in the REPL a bare equation like 4 + 5; prints its value instead of throwing it away
        self.repl = repl
        
    # adds one instruction to the end of the program
    def emit(self, op, arg, line):
        self.code.append((op, arg, line))

    # runs the generator on each statement and ends the program with HALT
    def generate(self, statements):
        for statement in statements:
            self.statements(statement)
        self.emit("HALT", None, 0)
        return self.code

    # check which statement type the statement is and generate accordingly
    def statements(self, statement):

        # print: generate the value, then print it
        if type(statement) == AST.printNode:
            self.equation(statement.value)
            self.emit("PRINT", None, statement.line)

        # assignment: generate the value, then store it in the variable's slot
        elif type(statement) == AST.assignNode:
            self.equation(statement.value)
            self.emit("STORE", statement.slot, statement.line)
            # remember the type now held in the slot so later loads know if they were promoted
            self.slotTypes[statement.slot] = statement.value.type

        # equation on its own: generate the value, then print it (REPL) or throw it away so the stack stays balanced
        elif type(statement) == AST.equationNode:
            self.equation(statement.value)
            
            if self.repl:
                self.emit("PRINT", None, statement.line)
            else:
                self.emit("POP", None, statement.line)

    # generates an equation in postorder: left side, right side, then the operator
    def equation(self, equation):

        # number: push the constant, a promoted int is just pushed as a float instead of needing I2F
        if type(equation) == AST.numberNode:
            if equation.type == "FLOAT":
                self.emit("PUSH", float(equation.value), equation.line)
            else:
                self.emit("PUSH", equation.value, equation.line)

        # variable: load from its slot, convert if semantic analysis promoted it to float
        elif type(equation) == AST.variableNode:
            self.emit("LOAD", equation.slot, equation.line)
            self.promote(equation)

        # operation: left, right, then the operator, convert the result if it was promoted
        elif type(equation) == AST.operationNode:
            self.equation(equation.left)
            self.equation(equation.right)
            self.emit(OPERATIONS[equation.operation], None, equation.line)
            self.promote(equation)

    # emits I2F if the semantic analyzer promoted this node from int to float
    # the analyzer overwrites the type of a promoted node, so the original type is worked out again here
    def promote(self, node):
        if node.type == "FLOAT" and self.naturalType(node) == "INT":
            self.emit("I2F", None, node.line)

    # the type a node would have had before any promotion happened to it
    def naturalType(self, node):
        if type(node) == AST.numberNode:
            return "INT" if type(node.value) == int else "FLOAT"
        if type(node) == AST.variableNode:
            return self.slotTypes[node.slot]
        #an operation is only a float naturally if one of its sides is
        if self.naturalType(node.left) == "FLOAT" or self.naturalType(node.right) == "FLOAT":
            return "FLOAT"
        return "INT"


# initialize and run the code generator on the analyzed AST
def generate(statements, slotTypes=None, repl=False):
    generator = codeGenerator(slotTypes, repl)
    return generator.generate(statements)

# function that returns the program in a readable manner, used for bug testing
# example display:   2  STORE 2      ; line 3
def listing(code):
    out = []
    for i, (op, arg, line) in enumerate(code):
        if arg is None:
            text = op
        else:
            text = "%s %s" % (op, arg)
        out.append("%3d  %-12s" % (i, text) + ("  ; line %d" % line if line else ""))
    return "\n".join(out)