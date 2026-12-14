class Inventory: # класс для хранения товаров
    def __init__(self): # вызов при создании объекта, задаёт пустой словарь
        self.items = {} # словарь: {"Название": {"qty": int, "price": float}}

     # помощник
    def _normalize(self, name): # приводим название к единому виду
        return name.strip().title()
    
    def _exists(self, name): # проверяем наличие товара в инвентаре
        return name in self.items

     # публичный интерфейс для меню
    def __len__(self): # сколько товаров
        return len(self.items)

    def is_empty(self): # пустой ли?
        return len(self.items) == 0

    def names(self): # список названий
        return list(self.items.keys())

     # Метод 1. Добавление нового товара
    def add_item(self, name, qty, price):
        name = self._normalize(name)
        if name == "":
            return "Ошибка: товар не указан."
        if qty < 0:
            return "Ошибка: количество не может быть отрицательным."
        if price < 0:
            return "Ошибка: цена не может быть отрицательной."
         # обновление если есть
        if self._exists(name):
            old_price = self.items[name]["price"]
            self.items[name]["qty"] += qty
            self.items[name]["price"] = price
            if old_price != price:
                return (f"Товар '{name}' обновлён. "
                        f"Цена изменена с {old_price} на {price}.")
            return f"Товар '{name}' обновлён."
        self.items[name] = {"qty": qty, "price": price}
        return f"Товар '{name}' добавлен."

     # Метод 2. Изменение количества товара
    def change_qty(self, name, new_qty):
        name = self._normalize(name)
        if not self._exists(name):        # несуществующая позиция
            return f"Ошибка: товара '{name}' нет на складе."
        if new_qty < 0:                   # отрицательное количество
            return "Ошибка: количество не может быть отрицательным."
        self.items[name]["qty"] = new_qty # изменение с уведомлением
        return f"Количество товара '{name}' изменено на {new_qty}."

     # Метод 3. Удаление позиции
    def remove_item(self, name):
        name = self._normalize(name)
        if not self._exists(name): # несуществующая позиция
            return f"Ошибка: товара '{name}' нет на складе."
        del self.items[name]       # удаление с уведомлением
        return f"Товар '{name}' удалён."

     # Метод 4. Просмотр списка и подсчёт общей стоимости
    def show_inventory(self):
        if self.is_empty():
            return "Инвентарь пуст."
        lines = ["\n--- Список товаров ---"]
        for name, data in self.items.items():
            cost = data["qty"] * data["price"]
            lines.append(f"{name}: {data['qty']} шт. × {data['price']} = {cost}")
        lines.append(f"\nОбщая стоимость: {self.total_value()}")
        return "\n".join(lines)

     # Метод 5. Подсчёт общей стоимости всех товаров
    def total_value(self):
        return sum(d["qty"] * d["price"] for d in self.items.values())


# создание пользовательского меню
MENU = """
=== Инвентарь товаров ===

1. Добавить новый товар
2. Изменить количество товара
3. Удалить существующий товар
4. Показать список со стоимостью
5. Показать общую стоимость товаров
0. Выход

Выберите действие: """


def main():
    inv = Inventory()

    while True:
        choice = input(MENU).strip()

        if choice == "1":  # добавить товар
            name = input("Название товара: ")
            try:  # проверка на значение для кол-ва
                qty = int(input("Количество: "))
            except ValueError:
                print("Ошибка: кол-во должно быть числом.")
                continue
            try:  # проверка на значение для стоимости
                price = float(input("Цена за единицу: "))
            except ValueError:
                print("Ошибка: цена должна быть числом.")
                continue
            print(inv.add_item(name, qty, price))

        elif choice == "2":  # изменить количество
            if inv.is_empty():
                print("Изменение невозможно, инвентарь товаров пуст.")
                continue
            print("Товары на складе:", ", ".join(inv.names()))
            name = input("Название товара: ")
            try:  # проверка на значение для кол-ва
                new_qty = int(input("Новое количество: "))
            except ValueError:
                print("Ошибка: количество должно быть целым числом.")
                continue
            print(inv.change_qty(name, new_qty))

        elif choice == "3":  # удалить товар
            if inv.is_empty():
                print("Удаление невозможно, инвентарь товаров пуст.")
                continue
            print("Товары на складе:", ", ".join(inv.names()))
            name = input("Название товара для удаления: ")
            print(inv.remove_item(name))

        elif choice == "4":  # показать список со стоимостью
            print(inv.show_inventory())

        elif choice == "5":  # вывод общей стоимости товаров
            if inv.is_empty():
                print("Подсчёт невозможен, инвентарь пуст.")
            else:
                print(f"Общая стоимость всех товаров: {inv.total_value()}")

        elif choice == "0":  # выход
            print("Работа завершена.")
            break
        else:
            print("Неверный пункт меню. Введите 1–5 или 0 для выхода.")


if __name__ == "__main__":
    main()