%{
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

extern int yylex();
extern int yyline;
extern int yycol;

int yyerror(const char *s);

#define MAX_ERRORS 100

typedef struct {
    char type[32];
    int line;
    int col;
    char message[512];
} ErrorItem;

typedef struct {
    char stmt_type[32];
    char normalized[4096];
    int error_count;
    int warning_count;
    ErrorItem errors[MAX_ERRORS];
} ParseResult;

ParseResult result = {0};

void add_error(const char *type, int line, int col, const char *message) {
    if (result.error_count < MAX_ERRORS) {
        strncpy(result.errors[result.error_count].type, type, 31);
        result.errors[result.error_count].line = line;
        result.errors[result.error_count].col = col;
        strncpy(result.errors[result.error_count].message, message, 511);
        result.error_count++;
    }
}
%}

%union {
    char *str;
    int num;
}

%token <str> IDENTIFIER STRING NUMBER FLOAT
%token <str> INT_TYPE VARCHAR_TYPE FLOAT_TYPE DATE_TYPE BOOL_TYPE
%token SELECT FROM WHERE INSERT INTO VALUES UPDATE SET DELETE
%token CREATE TABLE ALTER DROP ADD COLUMN
%token PRIMARY KEY FOREIGN REFERENCES
%token ORDER BY GROUP HAVING
%token JOIN INNER LEFT RIGHT OUTER ON
%token ASC DESC LIMIT OFFSET
%token AND OR NOT IN LIKE BETWEEN IS NULL_KW
%token DISTINCT ALL
%token SUM AVG COUNT MIN MAX
%token AS IF EXISTS
%token EQ NE LT GT LE GE PLUS MINUS MULT DIV MOD
%token LPAREN RPAREN COMMA SEMICOLON DOT
%token ERROR

%start query_list

%%

query_list
    : query
    | query_list SEMICOLON query
    ;

query
    : select_statement         { strcpy(result.stmt_type, "SELECT"); }
    | insert_statement         { strcpy(result.stmt_type, "INSERT"); }
    | update_statement         { strcpy(result.stmt_type, "UPDATE"); }
    | delete_statement         { strcpy(result.stmt_type, "DELETE"); }
    | create_statement         { strcpy(result.stmt_type, "CREATE"); }
    | alter_statement          { strcpy(result.stmt_type, "ALTER"); }
    | drop_statement           { strcpy(result.stmt_type, "DROP"); }
    ;

/* SELECT statement */
select_statement
    : SELECT select_list FROM table_ref opt_where opt_group opt_order opt_limit
    | SELECT select_list { add_error("syntaxique", yyline, yycol, "Mot-clé FROM manquant: SELECT doit avoir FROM"); }
    ;

select_list
    : MULT
    | DISTINCT select_item_list
    | select_item_list
    ;

select_item_list
    : select_item
    | select_item_list COMMA select_item
    ;

select_item
    : IDENTIFIER
    | IDENTIFIER DOT IDENTIFIER
    | expr AS IDENTIFIER
    | aggregate_func
    ;

aggregate_func
    : SUM LPAREN IDENTIFIER RPAREN
    | AVG LPAREN IDENTIFIER RPAREN
    | COUNT LPAREN MULT RPAREN
    | COUNT LPAREN IDENTIFIER RPAREN
    | MIN LPAREN IDENTIFIER RPAREN
    | MAX LPAREN IDENTIFIER RPAREN
    ;

table_ref
    : IDENTIFIER
    | IDENTIFIER IDENTIFIER
    | table_ref join_type JOIN IDENTIFIER ON join_condition
    | table_ref join_type JOIN IDENTIFIER { add_error("syntaxique", yyline, yycol, "JOIN doit avoir une clause ON"); }
    ;

join_type
    : INNER
    | LEFT OUTER
    | RIGHT OUTER
    | LEFT
    | RIGHT
    |
    ;

join_condition
    : IDENTIFIER DOT IDENTIFIER EQ IDENTIFIER DOT IDENTIFIER
    ;

opt_where
    :
    | WHERE where_clause
    ;

where_clause
    : expr
    | where_clause AND expr
    | where_clause OR expr
    ;

expr
    : IDENTIFIER comp_op expr_val
    | IDENTIFIER IN LPAREN expr_list RPAREN
    | IDENTIFIER LIKE STRING
    | IDENTIFIER BETWEEN expr_val AND expr_val
    | IDENTIFIER BETWEEN expr_val { add_error("syntaxique", yyline, yycol, "BETWEEN incomplet: utilisez BETWEEN value1 AND value2"); }
    | IDENTIFIER BETWEEN { add_error("syntaxique", yyline, yycol, "BETWEEN incomplet: utilisez BETWEEN value1 AND value2"); }
    | IDENTIFIER IS NULL_KW
    | LPAREN expr RPAREN
    ;

comp_op
    : EQ
    | NE
    | LT
    | GT
    | LE
    | GE
    ;

expr_val
    : NUMBER
    | STRING
    | IDENTIFIER
    ;

expr_list
    : expr_val
    | expr_list COMMA expr_val
    ;

opt_group
    :
    | GROUP BY group_item_list opt_having
    | GROUP group_item_list { add_error("syntaxique", yyline, yycol, "GROUP doit être suivi de BY"); }
    | GROUP { add_error("syntaxique", yyline, yycol, "GROUP doit être suivi de BY"); }
    ;

group_item_list
    : IDENTIFIER
    | group_item_list COMMA IDENTIFIER
    ;

opt_having
    :
    | HAVING expr
    ;

opt_order
    :
    | ORDER BY order_item_list
    | ORDER order_item_list { add_error("syntaxique", yyline, yycol, "ORDER doit être suivi de BY"); }
    | ORDER { add_error("syntaxique", yyline, yycol, "ORDER doit être suivi de BY"); }
    ;

order_item_list
    : order_item
    | order_item_list COMMA order_item
    ;

order_item
    : IDENTIFIER
    | IDENTIFIER ASC
    | IDENTIFIER DESC
    ;

opt_limit
    :
    | LIMIT NUMBER
    | LIMIT NUMBER OFFSET NUMBER
    ;

/* INSERT statement */
insert_statement
    : INSERT INTO IDENTIFIER LPAREN column_list RPAREN VALUES LPAREN value_list RPAREN
    | INSERT INTO IDENTIFIER VALUES LPAREN value_list RPAREN
    | INSERT IDENTIFIER { add_error("syntaxique", yyline, yycol, "INSERT doit avoir INTO"); }
    ;

column_list
    : IDENTIFIER
    | column_list COMMA IDENTIFIER
    ;

value_list
    : value
    | value_list COMMA value
    ;

value
    : NUMBER
    | STRING
    | NULL_KW
    ;

/* UPDATE statement */
update_statement
    : UPDATE IDENTIFIER SET assignment_list opt_where
    | UPDATE IDENTIFIER assignment_list opt_where { add_error("syntaxique", yyline, yycol, "UPDATE doit avoir SET"); }
    ;

assignment_list
    : assignment
    | assignment_list COMMA assignment
    ;

assignment
    : IDENTIFIER EQ expr_val
    ;

/* DELETE statement */
delete_statement
    : DELETE FROM IDENTIFIER opt_where
    | DELETE IDENTIFIER opt_where { add_error("syntaxique", yyline, yycol, "DELETE doit avoir FROM"); }
    ;

/* CREATE TABLE statement */
create_statement
    : CREATE TABLE IDENTIFIER LPAREN column_def_list RPAREN
    | CREATE TABLE IF NOT EXISTS IDENTIFIER LPAREN column_def_list RPAREN
    ;

column_def_list
    : column_def
    | column_def_list COMMA column_def
    ;

column_def
    : IDENTIFIER data_type col_constraints
    | PRIMARY KEY LPAREN IDENTIFIER RPAREN
    ;

data_type
    : INT_TYPE
    | VARCHAR_TYPE LPAREN NUMBER RPAREN
    | FLOAT_TYPE
    | DATE_TYPE
    | BOOL_TYPE
    ;

col_constraints
    :
    | NOT NULL_KW
    | PRIMARY KEY
    | FOREIGN KEY REFERENCES IDENTIFIER LPAREN IDENTIFIER RPAREN
    ;

/* ALTER TABLE statement */
alter_statement
    : ALTER TABLE IDENTIFIER ADD COLUMN column_def
    | ALTER TABLE IDENTIFIER DROP COLUMN IDENTIFIER
    ;

/* DROP statement */
drop_statement
    : DROP TABLE IDENTIFIER
    | DROP TABLE IF EXISTS IDENTIFIER
    ;

%%

int yyerror(const char *s) {
    /* We are collecting errors dynamically inside the rules now or lexically */
    /* Only add a generic syntax error if no specific error was captured */
    if (result.error_count == 0) {
        add_error("syntaxique", yyline, yycol, s);
    }
    return 0;
}
