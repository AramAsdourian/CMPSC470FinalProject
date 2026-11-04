################################################################################
# Team members: Aram Asdourian, Matthew Wybranski
# Semantic Analysis development lead: Aram Asdourian
# Date: 11/3/2026
# Description:
# implements the Semantic analysis for the calc language
################################################################################
import ASTclass as AST

class semanticError(Exception):
    def __init__(self, line, var):
        super().__init__(var)
        self.line = line
        self.var = var

    def __str__(self):
        return ("SEMANTIC ERROR on line " + str(self.line) + ": '" + self.var + "' is used before assignment")


class semanticAnalysis:
    def __init__(self):
        #just a symbol table, scopes are redundant because calc doesn't have nested functions
        self.symbols = {}

        #tracks how many slots are being used (len of the symbol table)
        self.slots = 0


    #runs the analyzer on each statement
    def analysis(self, statements):
        for statement in statements:
            self.statements(statement)

    #check which statement type the statement is and analyze accordingly
    def statements(self, statement):

        #if it is a print node, analyze the equation subtree and set back into value
        if type(statement) == AST.printNode:
            statement.value = self.equation(statement.value)
            return

        #if it is a assign statement-
        # analyze the equation subtree and assign the variables slot in the symbol table
        elif type(statement) == AST.assignNode:
            statement.value = self.equation(statement.value)
            varType = statement.value.type
            statement.slot = self.assign(statement.var, varType, statement.line)
            return

        #if it is a equation statement, analyze the equation
        elif type(statement) == AST.equationNode:
            statement.value = self.equation(statement.value)
            return

    #check which kind of equation it is and analyze accordingly
    def equation(self, equation):
        # if it is a number return the number
        if type(equation) == AST.numberNode:
            return equation

        #if it is a variable, find the type and slot of the var and return
        if type(equation) == AST.variableNode:
            equation.type, equation.slot = self.find(equation.var, equation.line)
            return equation

        #if it is a equation, analyze the left and right and promote int and set types accordingly
        if type(equation) == AST.operationNode:
            #get the left and right of the equation
            equation.left = self.equation(equation.left)
            equation.right = self.equation(equation.right)

            # if the types of left and right match make the equation that type
            if equation.left.type == equation.right.type:
                equation.type = equation.left.type

            #otherwise promotes the int to float
            else:
                equation.type = "FLOAT"
                if equation.left.type == "INT":
                    equation.left.type = "FLOAT"
                else:
                    equation.right.type = "FLOAT"
            return equation

        return

    #get the type and slot of a var in the symbol table
    def find(self, var, line):
        if var in self.symbols:
            return self.symbols[var]
        raise semanticError(line, var)

    #add variables to the symbol table
    def assign(self, var, varType, line):
        #if var is already assigned, get its existing slot and reassign it
        if var in self.symbols:
            slot = self.symbols[var][1]
            self.symbols[var] = (varType, slot)
            return slot

        #otherwise the var is assigned for the first time with a new slot
        slot = self.slots
        self.slots += 1
        self.symbols[var] = (varType, slot)
        return slot

#initialize and run the semantic analyzer on the AST
def analysis(statements):
    analyser = semanticAnalysis()
    analyser.analysis(statements)
    return analyser