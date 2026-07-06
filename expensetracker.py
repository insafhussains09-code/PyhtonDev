import json
import os
from datetime import datetime
from collections import defaultdict

class ExpenseTracker:
    def __init__(self, filename='expenses.json'):
        self.filename = filename
        self.expenses = []
        self.load_expenses()
    
    def load_expenses(self):
        """Load expenses from file"""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    self.expenses = json.load(f)
                print(f"✓ Loaded {len(self.expenses)} expenses from file")
            except Exception as e:
                print(f"Error loading expenses: {e}")
                self.expenses = []
        else:
            self.expenses = []
    
    def save_expenses(self):
        """Save expenses to file"""
        try:
            with open(self.filename, 'w') as f:
                json.dump(self.expenses, f, indent=4)
            print("✓ Expenses saved successfully")
        except Exception as e:
            print(f"Error saving expenses: {e}")
    
    def add_expense(self, amount, category, description):
        """Add a new expense"""
        if amount <= 0:
            print("❌ Amount must be greater than 0")
            return False
        
        expense = {
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'amount': amount,
            'category': category,
            'description': description
        }
        self.expenses.append(expense)
        print(f"✓ Expense added: ${amount} - {category} ({description})")
        self.save_expenses()
        return True
    
    def view_all_expenses(self):
        """Display all expenses"""
        if not self.expenses:
            print("❌ No expenses recorded yet")
            return
        
        print("\n" + "="*70)
        print(f"{'Date':<20} {'Category':<12} {'Amount':<10} {'Description':<20}")
        print("="*70)
        for expense in self.expenses:
            print(f"{expense['date']:<20} {expense['category']:<12} ${expense['amount']:<9.2f} {expense['description']:<20}")
        print("="*70)
    
    def get_total_expenses(self):
        """Calculate total expenses"""
        total = sum(expense['amount'] for expense in self.expenses)
        return total
    
    def get_category_summary(self):
        """Get expenses by category"""
        if not self.expenses:
            print("❌ No expenses to summarize")
            return
        
        category_totals = defaultdict(float)
        for expense in self.expenses:
            category_totals[expense['category']] += expense['amount']
        
        print("\n" + "="*40)
        print(f"{'Category':<20} {'Total':<15}")
        print("="*40)
        for category, total in sorted(category_totals.items()):
            print(f"{category:<20} ${total:<14.2f}")
        print("="*40)
        print(f"{'TOTAL':<20} ${sum(category_totals.values()):<14.2f}")
        print("="*40)
    
    def filter_by_category(self, category):
        """Filter expenses by category"""
        filtered = [exp for exp in self.expenses if exp['category'].lower() == category.lower()]
        
        if not filtered:
            print(f"❌ No expenses found in category: {category}")
            return
        
        print(f"\n📂 Expenses in '{category}':")
        print("="*70)
        print(f"{'Date':<20} {'Category':<12} {'Amount':<10} {'Description':<20}")
        print("="*70)
        total = 0
        for expense in filtered:
            print(f"{expense['date']:<20} {expense['category']:<12} ${expense['amount']:<9.2f} {expense['description']:<20}")
            total += expense['amount']
        print("="*70)
        print(f"Subtotal: ${total:.2f}")
        print("="*70)
    
    def delete_expense(self, index):
        """Delete an expense by index"""
        if 0 <= index < len(self.expenses):
            deleted = self.expenses.pop(index)
            print(f"✓ Deleted: ${deleted['amount']} - {deleted['category']}")
            self.save_expenses()
            return True
        else:
            print("❌ Invalid index")
            return False
    
    def show_statistics(self):
        """Display expense statistics"""
        if not self.expenses:
            print("❌ No expenses to analyze")
            return
        
        amounts = [exp['amount'] for exp in self.expenses]
        total = sum(amounts)
        average = total / len(amounts)
        max_expense = max(amounts)
        min_expense = min(amounts)
        
        print("\n" + "="*40)
        print("📊 EXPENSE STATISTICS")
        print("="*40)
        print(f"Total Expenses:  ${total:.2f}")
        print(f"Number of Items: {len(amounts)}")
        print(f"Average Expense: ${average:.2f}")
        print(f"Highest Expense: ${max_expense:.2f}")
        print(f"Lowest Expense:  ${min_expense:.2f}")
        print("="*40)


def display_menu():
    """Display main menu"""
    print("\n" + "="*40)
    print("💰 EXPENSE TRACKER MENU")
    print("="*40)
    print("1. Add Expense")
    print("2. View All Expenses")
    print("3. Total Expenses")
    print("4. Category Summary")
    print("5. Filter by Category")
    print("6. View Statistics")
    print("7. Delete Expense")
    print("8. Exit")
    print("="*40)


def main():
    tracker = ExpenseTracker()
    
    print("\n🎉 Welcome to Expense Tracker!")
    
    while True:
        display_menu()
        choice = input("Enter your choice (1-8): ").strip()
        
        if choice == '1':
            try:
                amount = float(input("Enter amount: $"))
                category = input("Enter category (e.g., Food, Transport, Entertainment): ")
                description = input("Enter description: ")
                tracker.add_expense(amount, category, description)
            except ValueError:
                print("❌ Please enter a valid amount")
        
        elif choice == '2':
            tracker.view_all_expenses()
        
        elif choice == '3':
            total = tracker.get_total_expenses()
            print(f"\n💵 Total Expenses: ${total:.2f}")
        
        elif choice == '4':
            tracker.get_category_summary()
        
        elif choice == '5':
            category = input("Enter category to filter: ")
            tracker.filter_by_category(category)
        
        elif choice == '6':
            tracker.show_statistics()
        
        elif choice == '7':
            tracker.view_all_expenses()
            try:
                index = int(input("Enter the index of expense to delete (starting from 0): "))
                tracker.delete_expense(index)
            except ValueError:
                print("❌ Please enter a valid index")
        
        elif choice == '8':
            print("\n👋 Thank you for using Expense Tracker. Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
