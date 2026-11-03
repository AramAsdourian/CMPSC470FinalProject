################################################################################
# Team members: Aram Asdourian, Matthew Wybranski
# scanner development lead: Aram Asdourian
# Date: 11/2/2026
# Description:
# implements the scanner for the calc language, returns the token stream
################################################################################
import re

#custom lexical error
class lexicalError(Exception):
    def __init__(self, line, char):
        super().__init__(char)
        self.line = line
        self.char = char

    def __str__(self):
        return ("LEXICAL ERROR on line " + str(self.line) + ": invalid character '" + self.char + "'")


#token class
class Token:
    def __init__(self, type, data, line):
        self.type = type
        self.data = data
        self.line = line

    #displays tokens in a neat manner, used for testing purposes
    #example display: (1, VARIABLE, xy)
    def __repr__(self):
        return("(" + str(self.line) + ", " + str(self.type) + ", " + str(self.data) + ")")

#the tokens and grammar for the calc language
GRAMMAR = [
    ("INT", r"[0-9]+"),
    ("FLOAT", r"[0-9]*\.[0-9]+"),
    ("ASSIGNMENT", r"="),
    ("ADDITION", r"\+"),
    ("SUBTRACT", r"\-"),
    ("MULTIPLY", r"\*"),
    ("DIVIDE", r"\/"),
    ("PRINT", r"print"),
    ("VARIABLE", r"[A-Za-z]+"),
    ("LEFTPARENTHESIS", r"\("),
    ("RIGHTPARENTHESIS", r"\)"),
    ("WHITESPACE", r"[ ]+"),
    ("NEWLINE", r"\n"),
    ("SEMICOLON", r";")
          ]
#a master grammar that combines all the previously listed grammars
#I referenced the example code provided by professor ennoure to learn how to create the master regex
MASTER = re.compile("|".join("(?P<%s>%s)" % g for g in GRAMMAR))



def scanner(input):
    #establishes variables to track the line and position of each lexeme
    line = 1
    position = 0
    #token stream that will be passed to the parser
    tokenStream = []


    #loops through every position in the input and matches to the master regex
    #a while loop is used as opposed to a for loop because-
    #the incremental must be dynamic based on the length of each lexeme visited
    while position < len(input):
        lexeme = MASTER.match(input, position)

        #if any lexeme doesnt match the master regex, throw error
        if not lexeme:
            raise lexicalError(line, input[position])
        else:
            #gets the type of the current lexeme (int, var, whitespace, etc.)
            type = lexeme.lastgroup
            #gets the full data of the current lexeme
            #  (ex: the current position might be 'p' but the group as a whole would be 'print')
            data = lexeme.group()

        #increments the line for each newline
        if type == "NEWLINE":
            line += 1
        #adds every lexeme to the token stream, ignoring whitespace
        elif type != "WHITESPACE":
            tokenStream.append(Token(type, data, line))

        #moves position to the end of the current lexeme
        #note: the intuitive option would be to increment by 1 for evry lexeme visited,-
        #    but deeper testing proves this does not work for lexemes that are longer than 1 character.-
        #    i.e. 'print' would be recognized as a print statement, but-
        #     after incremeted +1 'rint' would incorrectly be recognized as a variable
        position = lexeme.end()

    #finally appends an "End Of File" token and returns the strean
    tokenStream.append(Token("EOF", "", line))
    return tokenStream



