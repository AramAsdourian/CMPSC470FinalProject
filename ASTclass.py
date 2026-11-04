################################################################################
# Team members: Aram Asdourian, Matthew Wybranski
# parser development lead: Aram Asdourian
# Date: 11/2/2026
# Description:
# establishes the AST class used in parser and semantic analysis
################################################################################

#custom nodes for the AST
#variables in the init are set by the parser
#variables with None are set by the semantic analyzer
class printNode:
    def __init__(self, value, line):
        self.value = value
        self.line = line
        self.slot = None

class assignNode:
    def __init__(self, var, value, line):
        self.var = var
        self.value = value
        self.line = line

class equationNode:
    def __init__(self, value, line):
        self.value = value
        self.line = line

class numberNode:
    def __init__(self, value, line):
        self.value = value
        self.line =  line
        if type(value) == int:
            self.type = "INT"
        elif type(value) == float:
            self.type = "FLOAT"


class variableNode:
    def __init__(self, var, line):
        self.var = var
        self.line = line
        self.type = None
        self.slot = None

class operationNode:
    def __init__(self, operation, left, right, line):
        self.operation = operation
        self.left = left
        self.right = right
        self.line = line
        self.type = None


