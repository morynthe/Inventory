import pytest

from Inventory import Inventory

## Фикстуры


@pytest.fixture
def inventory():
    """Изначально пустой инвентарь: для проверки стартового состояния и негативных сценариев."""
    return Inventory()


@pytest.fixture
def stocked_inv():
    """Инвентарь с добавленными товарами: для проверки изменения, удаления и подсчёта айтемов."""
    inv = Inventory()
    inv.add_item("яблоко", 10, 50)
    inv.add_item("молоко", 2, 69.5)
    inv.add_item("печенье", 1, 120.0)
    return inv


## Обычные тесты (позитивные и негативные)


def test_add_item_positive(inventory):
    """Позитив: добавление нового товара создаёт запись, возвращает уведомление, счётчик товаров увеличивается, а инвентарь перестаёт быть пустым."""
    message = inventory.add_item("хлеб", 3, 40)
    assert message == "Товар 'Хлеб' добавлен."
    assert inventory.items["Хлеб"] == {"qty": 3, "price": 40}
    assert len(inventory) == 1
    assert inventory.is_empty() is False


def test_add_item_update_exists(stocked_inv):
    """Позитив: повторное добавление не создаёт дубликат - увеличивает количество и меняет цену; возвращает уведомление."""
    message = stocked_inv.add_item("Яблоко", 5, 60)
    assert message == "Товар 'Яблоко' обновлён. Цена изменена с 50 на 60."
    assert stocked_inv.items["Яблоко"]["qty"] == 15
    assert stocked_inv.items["Яблоко"]["price"] == 60
    assert len(stocked_inv) == 3


def test_add_item_update_same_price(stocked_inv):
    """Позитив: повторное добавление обновляет только количество товара; сообщение без уведомления про изменение цены."""
    message = stocked_inv.add_item("молоко", 3, 69.5)
    assert message == "Товар 'Молоко' обновлён."
    assert stocked_inv.items["Молоко"]["qty"] == 5
    assert stocked_inv.items["Молоко"]["price"] == 69.5
    assert len(stocked_inv) == 3


def test_add_item_update_without_duplicate(inventory):
    """Позитив: повторное добавление товаров с разным регистром обновляет существующую запись и не создаёт дубликат."""
    inventory.add_item("яблоко", 10, 50)
    message = inventory.add_item("ЯБЛОКО", 5, 50)
    assert message == "Товар 'Яблоко' обновлён."
    assert inventory.items["Яблоко"] == {"qty": 15, "price": 50}
    assert len(inventory) == 1
    assert inventory.names() == ["Яблоко"]


def test_change_qty_positive(stocked_inv):
    """Позитив: изменение количества существующего товара; входное имя нормализуется в 'Молоко', новое значение записывается в инвентарь."""
    message = stocked_inv.change_qty("  молоко ", 7)
    assert message == "Количество товара 'Молоко' изменено на 7."
    assert stocked_inv.items["Молоко"]["qty"] == 7


def test_remove_item_positive(stocked_inv):
    """Позитив: удаление существующего товара; запись исчезает из списка, счётчик товаров уменьшается, возвращается уведомление об удалении."""
    message = stocked_inv.remove_item("печенье")
    assert message == "Товар 'Печенье' удалён."
    assert "Печенье" not in stocked_inv.names()
    assert len(stocked_inv) == 2


def test_show_inventory_and_total(stocked_inv):
    """Позитив: отображение списка и подсчёт общей стоимости; проверяется формат строки для каждой позиции (кол-во х цена = стоимость)."""
    text = stocked_inv.show_inventory()
    assert text.splitlines() == [
        "",
        "--- Список товаров ---",
        "Яблоко: 10 шт. × 50 = 500",
        "Молоко: 2 шт. × 69.5 = 139.0",
        "Печенье: 1 шт. × 120.0 = 120.0",
        "",
        "Общая стоимость: 759.0",
    ]
    assert stocked_inv.total_value() == 759.0


def test_with_empty_inventory(inventory):
    """Негатив: в пустом инвентаре операции с отсутствующим товаром возвращают ошибку."""
    assert inventory.change_qty("хлеб", 1) == "Ошибка: товара 'Хлеб' нет на складе."
    assert inventory.remove_item("хлеб") == "Ошибка: товара 'Хлеб' нет на складе."
    assert inventory.is_empty() is True


def test_with_missing_item(stocked_inv):
    """Негатив: операции с несуществующим товаром в непустом инвентаре возвращают ошибку."""
    assert stocked_inv.change_qty("сыр", 3) == "Ошибка: товара 'Сыр' нет на складе."
    assert stocked_inv.remove_item("сыр") == "Ошибка: товара 'Сыр' нет на складе."
    assert len(stocked_inv) == 3


def test_empty_inventory_state(inventory):
    """Граница: пустой инвентарь - корректные значения по состоянию."""
    assert inventory.is_empty() is True
    assert len(inventory) == 0
    assert inventory.names() == []
    assert inventory.show_inventory() == "Инвентарь пуст."
    assert inventory.total_value() == 0


## Параметризованные тесты


@pytest.mark.parametrize(
    "name,expected",
    [
        ("  яблоко", "Яблоко"),
        ("  МОЛОКО  ", "Молоко"),
        ("красное яблоко", "Красное Яблоко"),
    ],
)
def test_name_normalization(inventory, name, expected):
    """Позитив (параметризованно): нормализация названия - регистр и обрезка пробелов."""
    message = inventory.add_item(name, 1, 1)
    assert message == f"Товар '{expected}' добавлен."
    assert inventory.names() == [expected]


@pytest.mark.parametrize(
    "qty, price, expected_cost",
    [
        (1, 10.0, 10.0),
        (10, 50.0, 500.0),
        (0, 99.9, 0.0),
        (3, 33.33, 99.99),
    ],
)
def test_total_value_parametrized(inventory, qty, price, expected_cost):
    """Позитив: проверка подсчёта стоимости для разных комбинаций количества и цены."""
    inventory.add_item("Товар", qty, price)
    assert inventory.items["Товар"] == {"qty": qty, "price": price}
    assert inventory.total_value() == pytest.approx(expected_cost)


@pytest.mark.parametrize("bad_qty", [-1, -10, -100])
def test_change_qty_negative_parametrized(stocked_inv, bad_qty):
    """Негатив: отрицательное количество отклоняется, товар не меняется."""
    message = stocked_inv.change_qty("яблоко", bad_qty)
    assert message == "Ошибка: количество не может быть отрицательным."
    assert stocked_inv.items["Яблоко"]["qty"] == 10


@pytest.mark.parametrize("bad_name", ["", "   ", "\t"])
def test_add_item_blank_name_parametrized(inventory, bad_name):
    """Негатив: пустые и пробельные названия не создают товар в инвентаре."""
    assert inventory.add_item(bad_name, 1, 10.0) == "Ошибка: товар не указан."
    assert inventory.is_empty() is True


@pytest.mark.parametrize(
    "qty, price, expected_message",
    [
        (-1, 10, "Ошибка: количество не может быть отрицательным."),
        (1, -0.5, "Ошибка: цена не может быть отрицательной."),
    ],
)
def test_add_item_negative_values_parametrized(inventory, qty, price, expected_message):
    """Негатив: при отрицательных значениях количества и цены товар не добавляется в инвентарь."""
    message = inventory.add_item("Сахар", qty, price)
    assert message == expected_message
    assert inventory.is_empty() is True


@pytest.mark.parametrize("bad_name", ["", "   ", "\t"])
def test_remove_item_blank_name_parametrized(stocked_inv, bad_name):
    """Негатив: удаление с пустым или пробелом в названии возвращает ошибку, инвентарь не меняется."""
    message = stocked_inv.remove_item(bad_name)
    assert message == "Ошибка: товара '' нет на складе."
    assert len(stocked_inv) == 3
