"""
Wybór interfejsu przez użytkownika.
"""
import psutil

def get_interfaces():
    """
    Wyświetla listę dostępnych interfejsów sieciowych i pozwala użytkownikowi
    wybrać jeden z nich poprzez podanie numeru. Zwraca nazwę wybranego interfejsu.
    """
    addrs = psutil.net_if_addrs()
    all_interface = list(addrs.keys())
    num_interfaces = len(all_interface)

    print("Dostepne interfejsy:")
    for index, (interface_name, _) in enumerate(addrs.items(), start=1):
        print(f"[{index}] {interface_name}")

    while True:
        try:
            choice_str = input(f"\nProszę podać numer interfejsu (1-{num_interfaces}): ")
            choice_num = int(choice_str)

            if 1 <= choice_num <= num_interfaces:
                selected_index = choice_num - 1
                selected_interface_name = all_interface[selected_index]
                break
            print(f"Błąd: Numer musi być w zakresie 1 do {num_interfaces}.")
        except ValueError:
            print("Błąd: Proszę wpisać poprawny numer.")

    return selected_interface_name
    