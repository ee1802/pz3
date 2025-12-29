import string


class CaesarDescriptor:
    """
    Дескриптор для шифра Цезаря.
    При присваивании строки шифрует её.
    При чтении возвращает зашифрованную строку.
    """

    def __init__(self, shift=3):
        self.shift = shift
        self.private_name = None

    def __set_name__(self, owner, name):
        # Создаем имя для скрытого атрибута
        self.private_name = f"_{name}"

    def __get__(self, instance, owner):
        if instance is None:
            return self
        # Возвращаем значение из скрытого атрибута
        return getattr(instance, self.private_name, None)

    def __set__(self, instance, value):
        # Логика шифрования срабатывает ПРИ ПРИСВАИВАНИИ
        if not isinstance(value, str):
            raise ValueError("Значение должно быть строкой")

        encrypted_value = self._transform(value, self.shift)
        # Сохраняем уже зашифрованное значение
        setattr(instance, self.private_name, encrypted_value)

    def _transform(self, text, shift):
        result = []
        # Работаем с английским алфавитом
        alphabet_lower = string.ascii_lowercase
        alphabet_upper = string.ascii_uppercase

        for char in text:
            if char in alphabet_lower:
                idx = alphabet_lower.index(char)
                # (idx + shift) % 26 меняет крч первую на последнюю и т д
                result.append(alphabet_lower[(idx + shift) % 26])
            elif char in alphabet_upper:
                idx = alphabet_upper.index(char)
                result.append(alphabet_upper[(idx + shift) % 26])
            else:
                # Знаки препинания и пробелы оставляем как есть
                result.append(char)
        return "".join(result)


class AtbashDescriptor:
    """
    Дескриптор для шифра Атбаш.
    """

    def __init__(self):
        self.private_name = None
        # Создаем таблицу перевода для быстродействия
        # maketrans создает замены
        self.trans_table = str.maketrans(
            string.ascii_letters,
            string.ascii_lowercase[::-1] + string.ascii_uppercase[::-1]
        )

    def __set_name__(self, owner, name):
        self.private_name = f"_{name}"

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return getattr(instance, self.private_name, None)

    def __set__(self, instance, value):
        if not isinstance(value, str):
            raise ValueError("Значение должно быть строкой")

        # Атбаш симметричен: шифрование = дешифровка
        transformed_value = value.translate(self.trans_table)
        setattr(instance, self.private_name, transformed_value)


class CipherMachine:
    """
    Класс, использующий дескрипторы.
    """
    # Создаем атрибуты-дескрипторы
    # shift=3 для классического Цезаря
    caesar_text = CaesarDescriptor(shift=3)
    # shift=-3 для дешифровки того, что зашифровано со сдвигом 3
    caesar_decoder = CaesarDescriptor(shift=-3)

    atbash_text = AtbashDescriptor()

    def __init__(self, initial_text):
        # Обычный атрибут для хранения оригинала
        self.original = initial_text

    # --- Тестирование ---


if __name__ == "__main__":
    text = "Hello, Python!"
    print(f"Исходный текст: {text}\n")

    # 1. Создаем экземпляр
    machine = CipherMachine(text)

    # 2. Проверяем Цезаря
    # Присваиваем исходный текст в дескриптор
    machine.caesar_text = text
    print(f"Цезарь (шифрование): {machine.caesar_text}")  # Khoor, Sbwkrq!

    # Проверяем дешифровку Цезаря
    # Берем зашифрованный текст и кладем в дескриптор с обратным сдвигом
    machine.caesar_decoder = machine.caesar_text
    print(f"Цезарь (дешифровка): {machine.caesar_decoder}")

    print("-" * 20)

    # 3. Проверяем Атбаш
    machine.atbash_text = text
    print(f"Атбаш (шифрование):  {machine.atbash_text}")  # Svool, Kbgslm!

    # Дешифровка Атбаша (просто прогоняем зашифрованное еще раз)
    encrypted_atbash = machine.atbash_text
    machine.atbash_text = encrypted_atbash
    print(f"Атбаш (дешифровка):  {machine.atbash_text}")