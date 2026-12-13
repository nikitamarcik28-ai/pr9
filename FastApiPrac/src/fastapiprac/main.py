import uvicorn   # Импортируем сервер uvicorn для запуска приложения
import json   # Импортируем модуль json для работы с файлами JSON
import os   # Импортируем модуль os для работы с путями файловой системы
from fastapi import FastAPI, HTTPException   # Импортируем класс FastAPI и класс ошибок HTTP
from pydantic import BaseModel   # Импортируем BaseModel для создания моделей валидации данных

app = FastAPI(title="FastAPIPractice", description="First FastAPI application")   # Создаем экземпляр приложения FastAPI с заголовком и описанием
BASE_DIR = os.path.dirname(os.path.abspath(__file__))   # Получаем абсолютный путь к папке, где лежит текущий файл
DATA_FILE = os.path.join(BASE_DIR, "data.json")   # Формируем полный путь к файлу data.json в этой же папке
try:   # Начинаем блок попытки выполнения кода
    with open(DATA_FILE, "r", encoding="utf-8") as f:   # Открываем файл data.json для чтения в кодировке utf-8 и автоматически закрываем его после
        data = json.load(f)   # Загружаем содержимое файла в переменную data (превращаем текст в словарь Питона)
except FileNotFoundError:   # Если файл не был найден (выпало исключение), выполняем код ниже
    data = {"books": []}   # Создаем пустой словарь с ключом "books" и пустым списком внутри

class Book(BaseModel):   # Объявляем класс Book, наследуясь от BaseModel (для валидации)
    id: int   # Объявляем поле id с типом целое число
    title: str   # Объявляем поле title с типом строка
    author: str   # Объявляем поле author с типом строка
    year: int   # Объявляем поле year с типом целое число
    genre: str   # Объявляем поле genre с типом строка
    price: float   # Объявляем поле price с типом число с плавающей точкой
    in_stock: bool   # Объявляем поле in_stock с типом логическое значение (True/False)

@app.get("/books", response_model=list[Book])   # Декоратор для GET-запроса по адресу /books, указываем что ответ будет списком книг
async def get_books():   # Объявляем асинхронную функцию для получения всех книг
    return data["books"]   # Возвращаем список книг из переменной data

@app.get("/books/{book_id}", response_model=Book)   # Декоратор для GET-запроса с параметром book_id, ответ - одна книга
async def get_book(book_id: int):   # Объявляем асинхронную функцию, принимающую ID книги как целое число
    for book in data["books"]:   # Запускаем цикл по всем книгам в списке
        if book["id"] == book_id:   # Проверяем, совпадает ли ID текущей книги с искомым
            return book   # Если совпало, возвращаем найденную книгу
    raise HTTPException(status_code=404, detail="Книга не найдена")   # Если цикл закончился и книги нет, вызываем ошибку 404

@app.post("/books", response_model=Book)   # Декоратор для POST-запроса для добавления новой книги
async def add_book(new_book: Book):   # Объявляем асинхронную функцию, принимающую объект новой книги
    for book in data["books"]:   # Запускаем цикл по существующим книгам
        if book["id"] == new_book.id:   # Проверяем, есть ли уже книга с таким же ID
            raise HTTPException(status_code=400, detail="Книга с таким ID уже есть")   # Если есть, возвращаем ошибку 400 (неверный запрос)
    data["books"].append(new_book.model_dump())   # Добавляем новую книгу в список (превращая объект в словарь)
    with open(DATA_FILE, "w", encoding="utf-8") as f:   # Открываем файл data.json для записи
        json.dump(data, f, ensure_ascii=False, indent=4)   # Записываем обновленный словарь data в файл с отступами
    return new_book   # Возвращаем добавленную книгу в качестве ответа

@app.delete("/books/{book_id}")   # Декоратор для DELETE-запроса для удаления книги
async def delete_book(book_id: int):   # Объявляем асинхронную функцию, принимающую ID книги
    for i, book in enumerate(data["books"]):   # Запускаем цикл с индексом (i) по всем книгам
        if book["id"] == book_id:   # Проверяем, совпадает ли ID текущей книги с искомым
            data["books"].pop(i)   # Удаляем книгу из списка по индексу i
            with open(DATA_FILE, "w", encoding="utf-8") as f:   # Открываем файл для записи
                json.dump(data, f, ensure_ascii=False, indent=4)   # Сохраняем обновленный список в файл
            return {"message": f"Книга с ID {book_id} удалена"}   # Возвращаем сообщение об успешном удалении
    raise HTTPException(status_code=404, detail="Книга не найдена")   # Если книгу не нашли, вызываем ошибку 404

@app.put("/books/{book_id}", response_model=Book)   # Декоратор для PUT-запроса для обновления книги
async def update_book(book_id: int, updated_book: Book):   # Объявляем функцию, принимающую ID и новые данные книги
    for i, book in enumerate(data["books"]):   # Запускаем цикл с индексом по книгам
        if book["id"] == book_id:   # Если ID совпал
            data["books"][i] = updated_book.model_dump()   # Заменяем старую книгу на новую (в виде словаря)
            with open(DATA_FILE, "w", encoding="utf-8") as f:   # Открываем файл для записи
                json.dump(data, f, ensure_ascii=False, indent=4)   # Сохраняем обновленные данные в файл
            return updated_book   # Возвращаем обновленную книгу
    raise HTTPException(status_code=404, detail="Книга не найдена")   # Если не нашли, выдаем ошибку 404

if __name__ == "__main__":   # Проверяем, что файл запущен напрямую, а не импортирован
    uvicorn.run(app, host="0.0.0.0", port=8000)   # Запускаем сервер на всех интерфейсах и порту 8000