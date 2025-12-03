#include <stdio.h>
#include <string.h>

struct log {
    int amount;
    char date[11];
    char description[100];
    int categoryID;
};

struct log expenses[1000];
int logID = 1001;
char category[6][20] = {"Food", "Transportation", "Entertainment", "Utilities", "Rent", "Others"};

void Menu();
void NewLog();
void ViewAllExpenses();
void SpendingByCategory();
void clear_buffer();

void clear_buffer() {
    int c;
    while ((c = getchar()) != '\n' && c != EOF);
}

int main () {
    int choice = 0;
    
    do {
        Menu();
        printf("Choose option: ");
        if (scanf("%d", &choice) == 1) {
            clear_buffer();
            switch(choice) {
                case 1:
                    NewLog();
                    break;
                case 2:
                    ViewAllExpenses();
                    break;
                case 3:
                    SpendingByCategory();
                    break;
                case 4:
                    printf("\nExiting...\n");
                    break;
                default: 
                    printf("\n\nEnter a valid number!\n\n");
            }
        } else {
            printf("\nInvalid input. Please enter a number.\n");
            clear_buffer();
        }
    } while(choice != 4);

    return 0;
}

void Menu() {
    printf("----- PERSONAL EXPENSE TRACKER -----\n\n");
    printf("(1) Log new expenses\n");
    printf("(2) View all expenses\n");
    printf("(3) View expenses by category\n");
    printf("(4) Exit\n\n");
}

void NewLog() {
    int current_index = logID - 1001;
    int category_choice = 0;

    if (current_index >= 1000) {
        printf("\nError: Expense log limit reached.\n\n");
        return;
    }

    printf("\n\n----- LOG NEW EXPENSES -----\n\n");
    printf("(1) Food\n");
    printf("(2) Transportation\n");
    printf("(3) Entertainment\n");
    printf("(4) Utilities\n");
    printf("(5) Rent\n");
    printf("(6) Others\n");
    printf("Choose Item Category: ");

    if (scanf("%d", &category_choice) != 1) {
        printf("\nInvalid input. Category must be a number.\n\n");
        clear_buffer();
        return;
    }
    clear_buffer();

    if (category_choice < 1 || category_choice > 6) {
        printf("\nInvalid category selection.\n\n");
        return; 
    }

    printf("Amount: ");
    if (scanf("%d", &expenses[current_index].amount) != 1) {  // Changed to %d for int
        printf("Invalid amount.\n");
        clear_buffer();
        return;
    }
    clear_buffer();

    expenses[current_index].categoryID = category_choice - 1;

    printf("Date (YYYY-MM-DD): ");
    if (fgets(expenses[current_index].date, sizeof(expenses[current_index].date), stdin) == NULL) {  // Fixed syntax
        printf("\nError reading date.\n\n");
        return;
    }
    // Remove newline character
    expenses[current_index].date[strcspn(expenses[current_index].date, "\n")] = '\0';

    printf("Description: ");
    if (fgets(expenses[current_index].description, sizeof(expenses[current_index].description), stdin) == NULL) {
        printf("\nError reading description.\n\n");
        return;
    }
    // Remove newline character
    expenses[current_index].description[strcspn(expenses[current_index].description, "\n")] = '\0';

    logID++;  // Increment for next log
    printf("\nExpense logged successfully!\n\n");
}

void ViewAllExpenses() {
    printf("\n\n----- ALL EXPENSES -----\n\n");
    if (logID == 1001) {
        printf("No expenses logged yet.\n\n");
        return;
    } else {
    printf("ID\tCategory\tAmount\tDate\tDescription\n");
    for (int i = 0; i < logID - 1001; i++) {
        printf("%d\t%s\t%d\t%s\t%s", i + 1001, category[expenses[i].categoryID], expenses[i].amount, expenses[i].date, expenses[i].description);
        printf("\n");
    }
    }
     

}

void SpendingByCategory() {
    printf("\n\n----- EXPENSES BY CATEGORY -----\n\n");
    int subtotal = 0;
    int viewchoice = 0;
    int num_expenses = logID - 1001;

    printf("(1) Food\n");
    printf("(2) Transportation\n");
    printf("(3) Entertainment\n");
    printf("(4) Utilities\n");
    printf("(5) Rent\n");
    printf("(6) Others\n");

    printf("Select category to view: ");
    if (scanf("%d", &viewchoice) != 1) {
        printf("\nInvalid input. Please enter a number.\n\n");
        clear_buffer();
        return;
    }
    clear_buffer();

    int connectcategory = viewchoice - 1;
    
    if (viewchoice <= 6 && viewchoice >= 1) {
        printf("ID:\tDate:\tAmount:\n");
        for (int i = 0; i < num_expenses; i++) {
            if (expenses[i].categoryID == connectcategory) {
                printf("%d\t%s\t%d", i + 1001, expenses[i].date, expenses[i].amount);
                printf("\n");
                subtotal = subtotal + expenses[i].amount;
            }
        }
    } else printf("\nInvalid category choice. Please select from 1 to 6.");

    printf("\nCategory: %s\n", category[connectcategory]);
    printf("Subtotal: %d\n\n", subtotal);
}