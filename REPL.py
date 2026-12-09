################################################################################
# Team members: Aram Asdourian, Matthew Wybranski
# REPL development lead: Matthew Wybranski
# Date: 12/9/2026
# Description:
# implements the interactive REPL for the calc language, each line goes through
# the whole pipeline (scanner, parser, semantic analysis, code gen, VM) while the
# variables are remembered from line to line
################################################################################
from Scanner import scanner, lexicalError
from Parser import parse, ParseError
from SemanticAnalysis import semanticAnalysis, semanticError
from CodeGen import generate
from VM import run


#reads one entry from the user, keeps asking for more lines until the statement ends with a semicolon
#returns None when the user wants to leave
def readEntry():
    try:
        text = input("calc> ")
        if text.strip() in ("exit", "quit"):
            return None

        #an empty line while continuing sends what is there to the parser so it can report the missing semicolon
        while text.strip() and not text.rstrip().endswith(";"):
            more = input("...  ")
            if more.strip() == "":
                break
            text += "\n" + more
    except (EOFError, KeyboardInterrupt):
        print()
        return None
    return text


def repl():
    #the three things that have to survive from line to line
    analyser = semanticAnalysis()   #symbol table and slot count
    slotTypes = {}                  #slot -> INT or FLOAT, used by code gen for I2F
    memory = {}                     #slot -> value, used by the VM

    print("Calc REPL, type exit to quit")
    while True:
        text = readEntry()
        if text is None:
            break
        if text.strip() == "":
            continue

        #save the state first so a line that fails leaves nothing behind
        saved = (dict(analyser.symbols), analyser.slots, dict(slotTypes), dict(memory))
        try:
            tokens = scanner(text)
            AST = parse(tokens)
            analyser.analysis(AST)
            code = generate(AST, slotTypes, repl=True)
            run(code, memory, trace=False)
        except (lexicalError, ParseError, semanticError, ZeroDivisionError) as error:
            print(error)
            #put everything back the way it was before this line
            analyser.symbols, analyser.slots = saved[0], saved[1]
            slotTypes.clear()
            slotTypes.update(saved[2])
            memory.clear()
            memory.update(saved[3])


if __name__ == "__main__":
    repl()