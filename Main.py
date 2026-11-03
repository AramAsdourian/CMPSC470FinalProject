################################################################################
# Team members: Aram Asdourian, Matthew Wybranski
# Main development lead: Aram Asdourian, Matthew Wybranski
# Date: 11/2/2026
# Description:
# runs the code from the other files
################################################################################

from Scanner import scanner
from Parser import parser, ASTtostr, parse

#TEMPORARY INPUT UNTIL REPL IS COMPLETED
input = open("test.txt", "r")
input = input.read()

#Step 1, scanner
tokenStream = scanner(input)
#print(tokenStream)

#Step 2, parser
AST = parse(tokenStream)
#print(ASTtostr(AST))
