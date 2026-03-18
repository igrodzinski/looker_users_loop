import sys
import os
import time
from tabulate import tabulate
from datetime import datetime
from IPython.display import clear_output

# Import z innej lokalizacji
current_dir = os.path.dirname(os.path.abspath(__file__))
target_path = os.path.abspath(os.path.join(current_dir, "../../looker_uprawnienia_wysylka"))
if target_path not in sys.path:
    sys.path.append(target_path)

import looker_uprawnienia_api_prod as api

def fetch_and_display_groups():
    try:
        # Pobieranie grup - pole user_count zwraca liczbę użytkowników w grupie
        groups = api.sdk.all_groups(fields="id, name, user_count")
        
        # Filtrowanie grup zaczynających się od "4"
        target_groups = [g for g in groups if g.name and g.name.startswith("4")]
        
        # Sortowanie alfabetyczne
        target_groups.sort(key=lambda x: x.name.lower())
        
        table_data = []
        for index, g in enumerate(target_groups, start=1):
            table_data.append([
                index,
                g.id,
                g.name,
                g.user_count if g.user_count is not None else 0
            ])

        # Czyszczenie komórki w Jupyterze
        clear_output(wait=True)
        print(f"--- Aktualizacja: {datetime.now().strftime('%H:%M:%S')} ---")
        print(f"Ogólna liczba grup (zaczynających się na '4'): {len(target_groups)}\n")

        headers = ["#", "ID grupy", "Nazwa grupy", "Ilość użytkowników"]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))

    except Exception as e:
        print(f"Błąd: {e}")

def main():
    INTERVAL = 300 # 5 minut
    try:
        while True:
            fetch_and_display_groups()
            time.sleep(INTERVAL)
    except KeyboardInterrupt:
        print("\nSkrypt został pomyślnie zatrzymany.")

if __name__ == "__main__":
    main()
