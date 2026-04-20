#include <stdio.h>
#include <stdlib.h>
#include <string.h>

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

extern ParseResult result;

extern int yyparse();
extern FILE *yyin;
extern int yylex();
extern char *yytext;

void escape_json_string(const char *input, char *output) {
    while (*input) {
        if (*input == '\"' || *input == '\\') {
            *output++ = '\\';
        }
        *output++ = *input++;
    }
    *output = '\0';
}

int main(int argc, char *argv[]) {
    if (argc < 2) {
        fprintf(stderr, "Usage: %s <sql_query>\n", argv[0]);
        printf("{\n  \"ok\": false,\n  \"statementType\": \"UNKNOWN\",\n  \"errors\": [{\"type\": \"usage\", \"position\": {\"ligne\": 1, \"colonne\": 0}, \"message\": \"Usage: sql_compiler <query>\"}],\n  \"suggestion\": \"Provide query\"\n}\n");
        return 1;
    }
    
    const char *query = argv[1];
    
    FILE *temp = tmpfile();
    if (!temp) {
        fprintf(stderr, "Could not create temp file\n");
        return 1;
    }
    
    fprintf(temp, "%s\n", query);
    fseek(temp, 0, SEEK_SET);
    
    yyin = temp;
    yyparse();
    fclose(temp);
    
    char escaped_msg[1024];

    printf("{\n");
    printf("  \"ok\": %s,\n", result.error_count == 0 ? "true" : "false");
    printf("  \"statementType\": \"%s\",\n", result.stmt_type[0] ? result.stmt_type : "SQL");
    
    printf("  \"errors\": [\n");
    for (int i = 0; i < result.error_count; i++) {
        escape_json_string(result.errors[i].message, escaped_msg);
        printf("    {\n");
        printf("      \"type\": \"%s\",\n", result.errors[i].type);
        printf("      \"position\": {\"ligne\": %d, \"colonne\": %d},\n", result.errors[i].line, result.errors[i].col);
        printf("      \"message\": \"%s\"\n", escaped_msg);
        printf("    }%s\n", i < result.error_count - 1 ? "," : "");
    }
    printf("  ],\n");
    printf("  \"suggestion\": \"%s\"\n", result.error_count > 0 ? "Revue des erreurs" : "✓ Valide");
    printf("}\n");
    
    return 0;
}
