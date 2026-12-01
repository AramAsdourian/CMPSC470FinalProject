################################################################################
# Team members: Aram Asdourian, Matthew Wybranski
# Main development lead: Aram Asdourian, Matthew Wybranski
# Date: 11/2/2026
# Description:
# runs the code from the other files
################################################################################

from Scanner import scanner
from Parser import ASTtostr, parse
from SemanticAnalysis import analysis
from CodeGen import generate, listing

#TEMPORARY INPUT UNTIL REPL IS COMPLETED
input = open("test.txt", "r")
input = input.read()

#Step 1, scanner
tokenStream = scanner(input)
#print(tokenStream)

#Step 2, parser
AST = parse(tokenStream)
#print(ASTtostr(AST))

#Step 3, semantic analysis
analysis = analysis(AST)
#a dictionary of each variable with its type and slot in symbol table
#print(analysis.symbols)
#how many slots the whole program uses
#print(analysis.slots)

# Step 4, code generation
code = generate(AST)
#print("\nCode Gen Test:")
#print(listing(code))