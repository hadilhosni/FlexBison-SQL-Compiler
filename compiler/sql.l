%{
#include <stdio.h>
#include <string.h>
#include "sql.tab.h"

int yyline = 1;
int yycol = 1;

#define YY_USER_ACTION \
    yylloc.first_line = yyline; \
    yylloc.first_column = yycol; \
    yycol += yyleng; \
    yylloc.last_line = yyline; \
    yylloc.last_column = yycol - 1;

extern void add_error(const char *type, int line, int col, const char *message);

%}

%option noyywrap
%option yylineno
%option case-insensitive

%%

-- Whitespace and comments
[ \t]+                  { /* skip */ }
\n                      { yyline++; yycol = 1; }
"--".*                  { /* SQL comment */ }

-- Keywords (case-insensitive)
SELEC|SELET|SELCT|SEECT|SLECT|LECT|SSELECT|SSLECT { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'SELEC' -> Correction: 'SELECT'"); return SELECT; }
UPDAT|UPDAE|UPDTE|UPATE|UDATE|PDATE { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'UPDAT' -> Correction: 'UPDATE'"); return UPDATE; }
INSER|INSET|INSRT|INERT|ISERT|SERT { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'INSER' -> Correction: 'INSERT'"); return INSERT; }
DELET|DELEE|DELTE|DEETE|DLETE|ELETE { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'DELET' -> Correction: 'DELETE'"); return DELETE; }
CREAT|CREAE|CRETE|CRATE|CEATE|REATE { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'CREAT' -> Correction: 'CREATE'"); return CREATE; }
DRO|DRP|DOP|ROP { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'DRO' -> Correction: 'DROP'"); return DROP; }
ALTE|ALER|ATER|LTER|ALTR { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'ALTE' -> Correction: 'ALTER'"); return ALTER; }
FRO|FRM|FOM|ROM { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'FRO' -> Correction: 'FROM'"); return FROM; }
WHER|WHEE|WHRE|WERE|HERE { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'WHER' -> Correction: 'WHERE'"); return WHERE; }
AN|AD|ND[^A-Z] { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'AN' -> Correction: 'AND'"); return AND; }
TABL|TABE|TALE|TBLE|ABLE { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'TABL' -> Correction: 'TABLE'"); return TABLE; }
BETWEE|BETWEN|BEWTEEN { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'BETWEE' -> Correction: 'BETWEEN'"); return BETWEEN; }
DSTINCT { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'DSTINCT' -> Correction: 'DISTINCT'"); return DISTINCT; }
CUNT|CONT|COUT|COUN { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'CUNT' -> Correction: 'COUNT'"); return COUNT; }
LKE|LIE { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'LKE' -> Correction: 'LIKE'"); return LIKE; }
INER|INNE|INNR { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'INER' -> Correction: 'INNER'"); return INNER; }
UNON|UNIO|NNION|UNOIN { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'UNON' -> Correction: 'UNION'"); /* UNION is not even a token but ok */ }
DSC|DES { add_error("lexicale", yyline, yycol - yyleng, "Mot-clé SQL mal orthographié: 'DSC' -> Correction: 'DESC'"); return DESC; }

SELECT                  { return SELECT; }
FROM                    { return FROM; }
WHERE                   { return WHERE; }
INSERT                  { return INSERT; }
INTO                    { return INTO; }
VALUES                  { return VALUES; }
UPDATE                  { return UPDATE; }
SET                     { return SET; }
DELETE                  { return DELETE; }
CREATE                  { return CREATE; }
TABLE                   { return TABLE; }
ALTER                   { return ALTER; }
DROP                    { return DROP; }
ADD                     { return ADD; }
COLUMN                  { return COLUMN; }
PRIMARY                 { return PRIMARY; }
KEY                     { return KEY; }
FOREIGN                 { return FOREIGN; }
REFERENCES              { return REFERENCES; }
ORDER                   { return ORDER; }
BY                      { return BY; }
GROUP                   { return GROUP; }
HAVING                  { return HAVING; }
JOIN                    { return JOIN; }
INNER                   { return INNER; }
LEFT                    { return LEFT; }
RIGHT                   { return RIGHT; }
OUTER                   { return OUTER; }
ON                      { return ON; }
ASC                     { return ASC; }
DESC                    { return DESC; }
LIMIT                   { return LIMIT; }
OFFSET                  { return OFFSET; }
AND                     { return AND; }
OR                      { return OR; }
NOT                     { return NOT; }
IN                      { return IN; }
LIKE                    { return LIKE; }
BETWEEN                 { return BETWEEN; }
IS                      { return IS; }
NULL                    { return NULL_KW; }
DISTINCT                { return DISTINCT; }
ALL                     { return ALL; }
SUM                     { return SUM; }
AVG                     { return AVG; }
COUNT                   { return COUNT; }
MIN                     { return MIN; }
MAX                     { return MAX; }
AS                      { return AS; }
IF                      { return IF; }
EXISTS                  { return EXISTS; }

-- Data types
INT|INTEGER|BIGINT      { yylval.str = strdup(yytext); return INT_TYPE; }
VARCHAR|TEXT|CHAR       { yylval.str = strdup(yytext); return VARCHAR_TYPE; }
FLOAT|DOUBLE|DECIMAL    { yylval.str = strdup(yytext); return FLOAT_TYPE; }
DATE|TIMESTAMP|DATETIME { yylval.str = strdup(yytext); return DATE_TYPE; }
BOOLEAN|BOOL            { yylval.str = strdup(yytext); return BOOL_TYPE; }

-- Operators
"="                     { return EQ; }
"!="                    { return NE; }
"<>"                    { return NE; }
"<"                     { return LT; }
">"                     { return GT; }
"<="                    { return LE; }
">="                    { return GE; }
"+"                     { return PLUS; }
"-"                     { return MINUS; }
"*"                     { return MULT; }
"/"                     { return DIV; }
"%"                     { return MOD; }

-- Punctuation
"("                     { return LPAREN; }
")"                     { return RPAREN; }
","                     { return COMMA; }
";"                     { return SEMICOLON; }
"."                     { return DOT; }

-- Literals
'[^']*'                 { yylval.str = strndup(yytext+1, yyleng-2); return STRING; }
\"[^\"]*\"              { yylval.str = strndup(yytext+1, yyleng-2); return STRING; }
[0-9]+                  { yylval.str = strdup(yytext); return NUMBER; }
[0-9]+\.[0-9]+          { yylval.str = strdup(yytext); return FLOAT; }

-- Identifiers and invalid conditions
[0-9]+[a-zA-Z_][a-zA-Z0-9_]* { add_error("lexicale", yyline, yycol - yyleng, "Identifiant invalide - ne peut pas commencer par un chiffre"); yylval.str = strdup(yytext); return IDENTIFIER; }
[a-zA-Z_][a-zA-Z0-9_]* { yylval.str = strdup(yytext); return IDENTIFIER; }

-- Unknown character (including invalid symbols like #, $, @)
[#$@&\[\]{}\~\^\`\\] { char msg[100]; sprintf(msg, "Caractère invalide: '%c'. Caractères autorisés: A-Z, a-z, 0-9, _, -, *, (, ), =, <, >, !, ., ,, ;, ', \"", yytext[0]); add_error("lexicale", yyline, yycol - yyleng, msg); return ERROR; }
.                       { char msg[100]; sprintf(msg, "Error: Unexpected character '%c'", yytext[0]); add_error("lexicale", yyline, yycol - yyleng, msg); return ERROR; }

%%
