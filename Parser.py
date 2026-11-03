################################################################################
# Team members: Aram Asdourian, Matthew Wybranski
# parser development lead: Aram Asdourian
# Date: 11/2/2026
# Description:
# implements the parser for the calc language
################################################################################


# grammar of calculator
# Grammar (no left recursion, one token of lookahead):
#   program -> stmt* EOF
#   statement    -> print | assign | equation
#   print    -> PRINT equation SEMICOLON
#   assign  -> VARIABLE ASSIGNMENT equation SEMICOLON
#   equation    -> term ((ADD | SUBTRACT) term)*
#   term -> factor ((MULTIPLY | DIVIDE factor))*
#   factor -> INT | FLOAT | VARIABLE | LEFTPARENTHESIS equation RIGHTPARENTHESIS

#grammar explanation in english
#    terminals will be marked with UPPERCASE and nonterminals will be marked with <>
# <program> can be any number of <statements> followed by the EOF (end of file)
#a <statement> can either be a <print> (print), <assignment>, or an <equation>
#a <print> is PRINT followed by an <equation> and ended with a SEMICOLON
# <assign> is a VARIABLE with an ASSIGNMENT (equals sign) followed by a <equation> and ended with a SEMICOLON
# <equation> is a <term> ADD or SUBTRACTED to zero or more <terms>, add and subtract come last according to pemdas
# a <term> is a <factor> MULTIPLIED or DIVIDED by zero or more factors, multiply and divide come second to last according to pemdas
# a <factor> can either be a INTEGER, FLOAT, VARIABLE, or a <equation> between a LEFTPARENTHESIS and RIGHTPARENTHESIS.
#         the parenthesised equation is reached first according to pemdas

#custom parse error
class ParseError(Exception):
    def __init__(self, line, expecting, found):
        super().__init__(found)
        self.line = line
        self.expecting = expecting
        self.found = found

    def __str__(self):
        return ("PARSE ERROR on line " + str(self.line) + ": expected " + self.expecting + " but found " + self.found)

#custom nodes for the AST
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


#parser class
class parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.index = 0

    #the start of the grammer, keeps adding statements until it encounters the end of file
    def program(self):
        statements = []
        while self.peek().type != "EOF":
            statements.append(self.statement())
        return statements

    #checks the current value without shifting the index
    def peek(self):
        return self.tokens[self.index]

    #checks the next value
    def peekNext(self):
        return self.tokens[self.index+1]

    #shifts the index by 1
    def next(self):
        token = self.tokens[self.index]
        self.index += 1
        return token

    #checks for a expected value and raises parseError if not found
    def expect(self, type, expecting):
        token = self.peek()
        #check for parse error (found unexpected token)
        if token.type != type:

            #get the found item and check if its EOF
            if token.type == "EOF":
                found = "End of file"
            else:
                found = token.data

            raise ParseError(token.line, expecting, found)
        return self.next()

    #equation, term, and factor work together to build a subtree from an equation using the proper precedance of operations
    def equation(self):
        #get the left side of the equation before moving on to add and subtract
        left = self.term()

        #finally prioritize creating nodes for add and subtract
        while self.peek().type in ("ADD", "SUBTRACT"):
            operation = self.next()
            left = operationNode(operation.data, left, self.term(), operation.line)
        return left

    def term(self):
        #get the left side of the term before moving on to multiply and divide
        left = self.factor()

        #next prioritize creating nodes for multiply and divide
        while self.peek().type in ("MULTIPLY", "DIVIDE"):
            operation = self.next()
            left = operationNode(operation.data, left, self.factor(), operation.line)
        return left

    def factor(self):
        #create nodes for the leftmost items
        token = self.peek()
        if token.type == "INT":
            self.next()
            return numberNode(int(token.data), token.line)
        if token.type == "FLOAT":
            self.next()
            return numberNode(float(token.data), token.line)
        if token.type == "VARIABLE":
            self.next()
            return variableNode(token.data, token.line)

        #recursively call equation again on anything in parenthesis since that takes precedance
        if token.type == "LEFTPARENTHESIS":
            self.next()
            innerEquation = self.equation()
            self.expect("RIGHTPARENTHESIS", ")")
            return innerEquation

        #if end of file is reached without completing the equation, raise parse error
        if token.type == "EOF":
            found = "end of file"
        else:
            found = token.data

        raise ParseError(token.line, "INT, FLOAT, VARIABLE, OR LEFTPARENTHESIS", found)

    #checks which kind of statement the current line is and parses accordingly
    def statement(self):
        #checks the first token
        token = self.peek()

        #if it is a PRINT token it is a print line, get the equation that is being printed and check for semicolon
        if token.type == "PRINT":
            self.next()
            value = self.equation()
            self.expect("SEMICOLON", "';'")

            #return the printnode with the equation subtree that is being printed
            return printNode(value, token.line)

        #if the token is VARIABLE and the next token is ASSIGNMENT, it is a assignment line
        #get the var being assigned and the value being assigned to it and check for semicolon
        if token.type == "VARIABLE" and self.peekNext().type == "ASSIGNMENT":
            var = self.next()
            self.next()
            value = self.equation()
            self.expect("SEMICOLON", "';'")

            #return the asignnode with the var and value subtrees
            return assignNode(var.data, value, var.line)

        #if tht token is INT, FLOAT. LEFTPARENTHESIS, or a VARIABLE that failed the assignment check above, it is a equation line
        # get the value of equation and check for semicolon
        if token.type in ("INT", "FLOAT", "VARIABLE", "LEFTPARENTHESIS"):
            value = self.equation()
            self.expect("SEMICOLON", "';'")

            #return equationNode with the equation subtree
            return equationNode(value, token.line)

        #if all previous checks failed, raise a parseError
        raise ParseError(token.line, "PRINT, INT, FLOAT, VARIABLE, LEFTPARENTHESIS", token.data)

#function to call the parser on a tokenstream
def parse(tokenStream):
    p = parser(tokenStream)
    return p.program()

#function that returns the tree in a readable manner, used for bug testing
def ASTtostr(node, depth=0):
    pad = "  " * depth
    if isinstance(node, list):
        return "\n".join(ASTtostr(s, depth) for s in node)
    if isinstance(node, printNode):
        return f"{pad}Print\n" + ASTtostr(node.value, depth + 1)
    if isinstance(node, assignNode):
        return f"{pad}Assign {node.var}\n" + ASTtostr(node.value, depth + 1)
    if isinstance(node, equationNode):
        return f"{pad}Equation\n" + ASTtostr(node.value, depth + 1)
    if isinstance(node, numberNode):
        return f"{pad}Number {node.value}\n"
    if isinstance(node, variableNode):
        return f"{pad}Variable {node.var}\n"
    if isinstance(node, operationNode):
        return f"{pad}Operation {node.operation}\n" + ASTtostr(node.left, depth + 1) + ASTtostr(node.right, depth + 1)
    return f"{pad}?"
