################################################################################
# Team members: Aram Asdourian, Matthew Wybranski
# Main development lead: Aram Asdourian, Matthew Wybranski
# Date: 11/2/2026
# Last update: 12/9/2026
# Description:
# runs the code from the other files
#   python Main.py              shows a menu (REPL or run a file)
#   python Main.py test.txt     runs a program from a file
################################################################################

import sys

from Scanner import scanner, lexicalError
from Parser import ASTtostr, parse, ParseError
from SemanticAnalysis import analysis, semanticError
from CodeGen import generate, listing
from VM import run
from REPL import repl

def runFile(filename):
    # a bad filename or a bad program prints a message instead of crashing the menu
    try:
        file = open(filename, "r").read()
    except OSError:
        print("\nCannot open file '" + filename + "'")
        return
    
    #Step 1, scanner
    try:
        tokenStream = scanner(file)
        print("----------STAGE 1: SCANNER | OUTPUT : TOKEN STREAM----------")
        print(tokenStream)
    except lexicalError as e:
        print(e)
        return


    #Step 2, parser
    try:
        AST = parse(tokenStream)
        print("----------STAGE 2: PARSER | OUTPUT : AST----------")
        print(ASTtostr(AST))
    except ParseError as e:
        print(e)
        return


    #Step 3, semantic analysis
    try:
        analyser = analysis(AST)
        # a dictionary of each variable with its type and slot in symbol table
        print("----------STAGE 3: ANALYSIS | OUTPUT : SYMBOL TABLE----------")
        print("symbol table: ", analyser.symbols)
        # how many slots the whole program uses
        # print(analyser.slots)
    except semanticError as e:
        print(e)
        return


    # Step 4, code generation
    code = generate(AST)
    #print("\nCode Gen Test:")
    print("----------STAGE 4: CODE GENERATION | OUTPUT : BYTECODE----------")
    print( listing(code))

    # Step 5, virtual machine
    print("----------STAGE 5: VIRTUAL MACHINE | OUTPUT : STACK----------")
    try:
        run(code, trace=True)
        
        print("----------FINAL OUTPUT----------")
        run(code, trace=False)
    except ZeroDivisionError as e:
        print(e)

def menu():
    while True:
        print("\nCalc")
        print("  1. REPL (type calc code at a prompt)")
        print("  2. Run a file")
        print("  3. Quit")
        try:
            choice = input("Choose 1, 2, or 3: ").strip()
            if choice == "1":
                repl()
            elif choice == "2":
                filename = input("File location: ").strip().strip('"')
                if filename != "":
                    runFile(filename)
            elif choice == "3":
                break
            else:
                print("\nPlease enter 1, 2, or 3")
        except (EOFError, KeyboardInterrupt):
            print()
            break

if len(sys.argv) > 1:
    runFile(sys.argv[1])
else:
    menu()
