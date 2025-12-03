#include <stdio.h>
#include <string.h>
#include <time.h> // Checking expired items

struct Item {
    int code;
    char name[100];
    int quantity;
    char expiration[11]; 
}; //struct groups mult. var. instead of individual arrays

struct Item inventory[100]; //up to 100 items only
int itemCount = 0; 
int nextCode = 1001; //ID start at 1001

//declaring functions, each purpose is self-explanatory
void Menu();
void NewItem();
void ViewAllItems();
void userSearch();
void updateQuantities();
void lowStock();
void expiredStocks();
void removeItem();
void clearFunc();

int main() 
{
    int choice = 0;

    do //this do-while menu block will keep running as long as the user input is not 8 aka exit
    {
        Menu(); //will display menu options
        printf("Choose option: ");
     
        if (scanf("%d", &choice) == 1) //when the program successfully read an input
        {
            clearFunc(); //clear input buffer
            switch(choice) //user choice, much cleaner than if else if
            {
                case 1:
                    NewItem(); //a specific function will be called depending on user input
                    break; //stop switching
                case 2:
                    ViewAllItems();
                    break;
                case 3:
                    userSearch();
                    break;
                case 4:
                    updateQuantities();
                    break;
                case 5:
                    lowStock();
                    break;
                case 6:
                    expiredStocks();
                    break;
                case 7:
                    removeItem();
                    break;
                case 8:
                    printf("Exit program\n");
                    break;
                default: //for numerical invalid inputs
                    printf("Invalid input! Try again.\n"); 
            }
        }
        else //if a user entered non-numerical characters
        {
            printf("Invalid input! Please enter a number.\n");
            clearFunc();
        }
    } while(choice != 8); //program running until user chose exit/8

    return 0; //program finished successfully
}

void clearFunc()
{
    while(getchar() != '\n'); //loop continue as long as "Enter" is not read
}
void Menu() //printed menu text
{
    printf("\n--- INVENTORY MANAGEMENT SYSTEM ---\n");
    printf("1. New item\n");
    printf("2. View all items\n");
    printf("3. Search item\n");
    printf("4. Update quantity\n");
    printf("5. View low stock items\n");
    printf("6. View expired items\n");
    printf("7. Remove item\n");
    printf("8. Exit\n");
    printf("-----------------------------------\n");
}
void NewItem()
{
    char newName[100];
    char newExpiration[11];
    int newQuantity;

    printf("\n--- Add New Item ---\n");
    
    printf("Enter item name: "); 
    fgets(newName, 100, stdin); //used fgets to avoid previous problems 
    newName[strcspn(newName, "\n")] = 0; //Ends the string if we pressed Enter

    for (int i = 0; i < itemCount; i++) //to check possible duplicates
    { //strcmp returns 0 if strings are identical
        if (strcmp(inventory[i].name, newName) == 0) //if identical strings are detected...
        {
            printf("Error: Item '%s' already exists.\n", newName); //inform user
            printf("Found existing item: ID %d, Qty %d, Exp %s\n", //
                   inventory[i].code, inventory[i].quantity, inventory[i].expiration);
            return; //exit function
        }
    }

    printf("Enter quantity: ");
    //looping if scanf fails
    while(scanf("%d", &newQuantity) != 1) {
        printf("Invalid input. Please enter a number: ");
        clearFunc(); //clear bad input
    }
    clearFunc(); 

    printf("Enter expiry date (YYYY-MM-DD or N/A): ");
    fgets(newExpiration, 11, stdin); //will only read up to 10 characters
    newExpiration[strcspn(newExpiration, "\n")] = 0; //remove \n
    
    //if user just hit Enter, automatically N/A
    if (strlen(newExpiration) == 0) {
        strcpy(newExpiration, "N/A");
    }

    inventory[itemCount].code = nextCode;
    inventory[itemCount].quantity = newQuantity;
    strcpy(inventory[itemCount].name, newName);
    strcpy(inventory[itemCount].expiration, newExpiration);

    printf("\nSUCCESS: Added item '%s' with ID %d.\n", 
           inventory[itemCount].name, inventory[itemCount].code);

    itemCount++; //next item 
    nextCode++; //next item's ID
    
    printf("\nPress enter to continue.");
    clearFunc(); //User press Enter
}
void ViewAllItems() 
{
    printf("\n=== All inventory items ===\n");
    //if there's no item in inventory
    if (itemCount == 0) {
        printf("No items in inventory.\n");
        return; //to avoid printing empty table
    }
    //negative %-s left aligns my texts with maximum spaces. tried \t but the spacing were uneven and messy.
    printf("%-6s %-25s %-10s %-10s\n", "ID", "Name", "Quantity", "Expiry Date");
    printf("==============================================================\n");

    for(int i = 0; i < itemCount; i++) {
        printf("%-6d %-25s %-10d %-10s\n", 
               inventory[i].code, 
               inventory[i].name, 
               inventory[i].quantity, 
               inventory[i].expiration);
    }
    
    printf("\nPress enter to continue.");
    clearFunc();
}
void userSearch()
{
    int searchChoice;
    int found = 0; // 0=false, 1=true
    //allow user to search through ID or item name
    printf("\n--- Search Item ---\n");
    printf("Search by: (1) ID or (2) Name? "); 
    
    if (scanf("%d", &searchChoice) != 1) {
        clearFunc();
        printf("Invalid input. Please enter 1 or 2.\n");
        return;
    }
    clearFunc();

    if (searchChoice == 1) //search by ID
    {
        int searchID;
        printf("Enter Item ID to search: ");
        if (scanf("%d", &searchID) != 1) {
            clearFunc();
            printf("Invalid ID.\n");
            return;
        }
        clearFunc(); 
        for (int i = 0; i < itemCount; i++)
        {
            if (inventory[i].code == searchID)
            {
                printf("\n--- Item Found ---\n");
                printf("Item ID: \t%d\n", inventory[i].code);
                printf("Item Name: \t%s\n", inventory[i].name);
                printf("Quantity: \t%d\n", inventory[i].quantity);
                printf("Expiry Date: \t%s\n", inventory[i].expiration);
                found = 1; //an item has been found
                break; //stops loop after successfully finding the ID
            }
        }

        if (found == 0) { //item not found
            printf("\nItem with ID %d not found.\n", searchID);
        }
    }
    else if (searchChoice == 2)
    {
        char searchName[100];
        printf("Enter Item Name to search: ");
        fgets(searchName, 100, stdin);
        searchName[strcspn(searchName, "\n")] = 0; //remove newline

        for (int i = 0; i < itemCount; i++)
        {//strcmp to find names/strings
            if (strcmp(inventory[i].name, searchName) == 0)
            {
                printf("\n--- Item Found ---\n");
                printf("Item ID: \t%d\n", inventory[i].code);
                printf("Item Name: \t%s\n", inventory[i].name);
                printf("Quantity: \t%d\n", inventory[i].quantity);
                printf("Expiry Date: \t%s\n", inventory[i].expiration);
                found = 1;
                break; 
            }
        }

        if (found == 0) {
            printf("\nItem with name '%s' not found.\n", searchName);
        }
    }
    else
    {
        printf("Invalid choice. Please enter 1 or 2.\n");
    }

    printf("\nPress enter to continue.");
    clearFunc();
}
void updateQuantities() 
{
    int choice = 0;
    int itemUpdate = 0;
    int itemUpdateFound = -1; 

    printf("\n--- Update Quantity ---\n");
    printf("Search by: (1) ID or (2) Name? ");
    scanf("%d", &choice);
    clearFunc();

    //same as userSearch
    if (choice == 1) {
        printf("Enter Item ID: ");
        scanf("%d", &itemUpdate);
        clearFunc();
        
        for (int i = 0; i < itemCount; i++) {
            if (inventory[i].code == itemUpdate) {
                itemUpdateFound = i; 
                break;
            }
        }
    } else if (choice == 2) {
        char searchName[100];
        printf("Enter Item Name: ");
        fgets(searchName, 100, stdin);
        searchName[strcspn(searchName, "\n")] = 0; 
        
        for (int i = 0; i < itemCount; i++) {
            if (strcmp(inventory[i].name, searchName) == 0) {
                itemUpdateFound = i; 
                break;
            }
        }
    } else {
        printf("Invalid choice.\n");
        return;
    }

    //program found the item
    if (itemUpdateFound != -1) {
        int index = itemUpdateFound; 
        int updateType, newAmount;

        printf("\nFound Item: %s\n", inventory[index].name);
        printf("Current quantity: %d\n", inventory[index].quantity);
        printf("(1) Add stock, (2) Remove stock, or (3) Set new quantity? ");
        scanf("%d", &updateType);
        clearFunc();

        printf("Enter amount: ");
        scanf("%d", &newAmount);
        clearFunc();

        if (updateType == 1) { //Add stock
            inventory[index].quantity += newAmount; 
            printf("SUCCESS: Added %d. New quantity is %d.\n", newAmount, inventory[index].quantity);
        } else if (updateType == 2) { //Remove stock
            if (newAmount > inventory[index].quantity) { //check stocks first to avoid negative stocks
                printf("Error: Cannot remove %d. Only %d in stock.\n", newAmount, inventory[index].quantity);
            } else {
                inventory[index].quantity -= newAmount; //successfully removing quantity after checking
                printf("SUCCESS: Removed %d. New quantity is %d.\n", newAmount, inventory[index].quantity);
            }
        } else if (updateType == 3) { //new amount
            inventory[index].quantity = newAmount;
            printf("SUCCESS: Quantity set to %d.\n", newAmount);
        } else {
            printf("Invalid update type.\n");
        }
    } else {
        printf("Error: Item not found.\n");
    }
    
    printf("\nPress enter to continue.");
    clearFunc();
}
void lowStock() 
{
    int stockWarning = 10; //warning level
    int noLowStock = 1; //No low stock found yet

    printf("\n\n=== LOW STOCK ITEMS (Warning: %d or less) ===\n", stockWarning);
    //same as viewallitems
    printf("%-6s %-25s %-10s %-10s\n", "ID", "Name", "Quantity", "Expiry Date");
    printf("==============================================================\n");

    for (int i = 0; i < itemCount; i++) //checking items
    {
        if (inventory[i].quantity <= stockWarning) //check quantity of items
        {//prints the low stock item
            printf("%-6d %-25s %-10d %-10s\n", 
                   inventory[i].code, 
                   inventory[i].name, 
                   inventory[i].quantity, 
                   inventory[i].expiration);
            noLowStock = 0; //a single low stock item will trigger to set noLowStock to false
        }
    }

    if (noLowStock == 1) //if noLowStock is still set to 1
    {
        printf("No low stock items found.\n");
    }

    printf("\n\nPress enter to continue.");
    clearFunc();
}
void expiredStocks() 
{
    char todayDate[11]; 
    time_t t = time(NULL); //get date today
    struct tm *tm = localtime(&t); //local time
    strftime(todayDate, sizeof(todayDate), "%Y-%m-%d", tm); //format to YYYY-MM-DD
    
    printf("\n\n=== EXPIRED ITEMS (as of %s) ===\n", todayDate);
    
    printf("%-6s %-25s %-10s %-10s\n", "ID", "Name", "Quantity", "Expiry Date");
    printf("==============================================================\n");

    int foundExpired = 0; 

    for (int i = 0; i < itemCount; i++) 
    { //if the user entered N/A or n/a, we skip the loop and move to next item
        if (strcmp(inventory[i].expiration, "N/A") == 0 || strcmp(inventory[i].expiration, "n/a") == 0)
        {
            continue; 
        }
        // our date acts like strings, this if-block compares date and prints expired ones
        if (strcmp(inventory[i].expiration, todayDate) < 0) 
        {
            printf("%-6d %-25s %-10d %-10s (Expired!)\n", 
                   inventory[i].code, 
                   inventory[i].name, 
                   inventory[i].quantity,  
                   inventory[i].expiration);
            foundExpired = 1;  //we found an expired item
        }
    }

    if (foundExpired == 0) 
    {
        printf("No expired items found.\n");
    }

    printf("\n\nPress enter to continue.");
    clearFunc();
}
void removeItem()
{
    int searchID;
    int foundIndex = -1; //-1 = not found

    printf("\n--- Remove Item ---\n");
    printf("Enter Item ID to remove: ");

    if (scanf("%d", &searchID) != 1) {
        clearFunc();
        printf("Invalid ID.\n");
        return;
    }
    clearFunc();
    //finding index of item
    for (int i = 0; i < itemCount; i++) {
        if (inventory[i].code == searchID) {
            foundIndex = i;  //item found at index i
            break; //stop loop
        }
    }
    if (foundIndex == -1) {
        printf("Error: Item with ID %d not found.\n", searchID);
    } else { //confirm if the user truly wants to remove an item
        printf("Found item: %s (ID: %d)\n", inventory[foundIndex].name, inventory[foundIndex].code);
        printf("Are you sure you want to remove this item? (y/n): ");
        
        char confirm = 'n';
        scanf(" %c", &confirm); 
        clearFunc();
        if (confirm == 'y' || confirm == 'Y')
        {
            for (int i = foundIndex; i < itemCount - 1; i++) //start where we want to remove item
            { //applying shift left
                inventory[i] = inventory[i + 1]; 
                //tells the next item to fill gap
                // i - 1 will just duplicate previous item, the gap still there, next items not moving.
                //the id remains with the item
                //inventory are just spaces where structs occupy
            }
            itemCount--; //decrement item count
            
            printf("SUCCESS: Item removed.\n");
        } else {
            printf("Removal cancelled.\n");
        }
    }

    printf("\nPress enter to continue.");
    clearFunc();
}