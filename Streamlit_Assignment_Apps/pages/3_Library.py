"""A5-II: Library management system. Books are saved in data/library_books.json."""
import json
import shutil
from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).parent.parent / "data"
LIBRARY_FILE = DATA / "library_books.json"
STARTER_FILE = DATA / "books.json"


class BookNotFoundError(Exception):
    pass


class BookNotAvailableError(Exception):
    pass


class Book:
    def __init__(self, book_id, title, author, available=True, issued_to=None):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.available = available
        self.issued_to = issued_to

    def to_dict(self):
        return self.__dict__


class Library:
    def __init__(self, path):
        self.path = path
        if not path.exists():                      # first run: start from the sample books
            shutil.copy(STARTER_FILE, path)
        self.books = self.load()

    def load(self):
        try:
            with open(self.path) as f:
                return [Book(**d) for d in json.load(f)]
        except json.JSONDecodeError:
            st.warning("Library file was corrupted, starting with an empty library.")
            return []

    def save(self):
        with open(self.path, "w") as f:
            json.dump([b.to_dict() for b in self.books], f, indent=2)

    def find(self, book_id):
        for b in self.books:
            if b.book_id == book_id:
                return b
        raise BookNotFoundError(f"No book with id {book_id}")

    def add(self, book_id, title, author):
        if not book_id or not title or not author:
            raise ValueError("Book id, title and author are all required")
        if any(b.book_id == book_id for b in self.books):
            raise ValueError(f"Book id {book_id} already exists")
        self.books.append(Book(book_id, title, author))
        self.save()

    def issue(self, book_id, user_id):
        if not user_id:
            raise ValueError("Enter a user id")
        book = self.find(book_id)
        if not book.available:
            raise BookNotAvailableError(f"'{book.title}' is already issued to {book.issued_to}")
        book.available = False
        book.issued_to = user_id
        self.save()

    def return_book(self, book_id):
        book = self.find(book_id)
        if book.available:
            raise ValueError(f"'{book.title}' was not issued")
        book.available = True
        book.issued_to = None
        self.save()

    def search(self, word):
        word = word.lower()
        return [b for b in self.books if word in b.title.lower() or word in b.author.lower()]


st.title("Library")
lib = Library(LIBRARY_FILE)
book_ids = [b.book_id for b in lib.books]

tab_issue, tab_return, tab_add = st.tabs(["Issue a book", "Return a book", "Add a book"])

with tab_issue:
    with st.form("issue"):
        book_id = st.selectbox("Book", book_ids)
        user_id = st.text_input("User id", placeholder="U101")
        if st.form_submit_button("Issue"):
            try:
                lib.issue(book_id, user_id.strip())
                st.success(f"Issued {book_id} to {user_id}")
            except (BookNotFoundError, BookNotAvailableError, ValueError) as e:
                st.error(str(e))

with tab_return:
    with st.form("return"):
        book_id = st.selectbox("Book", book_ids, key="return_book")
        if st.form_submit_button("Return"):
            try:
                lib.return_book(book_id)
                st.success(f"Returned {book_id}")
            except (BookNotFoundError, ValueError) as e:
                st.error(str(e))

with tab_add:
    with st.form("add", clear_on_submit=True):
        new_id = st.text_input("Book id", placeholder="B006")
        title = st.text_input("Title")
        author = st.text_input("Author")
        if st.form_submit_button("Add book"):
            try:
                lib.add(new_id.strip(), title.strip(), author.strip())
                st.success(f"Added '{title}'")
            except ValueError as e:
                st.error(str(e))

st.subheader("Books")
word = st.text_input("Search by title or author")
books = lib.search(word) if word else lib.books
if books:
    st.dataframe(pd.DataFrame([b.to_dict() for b in books]), hide_index=True)
else:
    st.info("No matching books.")

if st.button("Reset library to sample books"):
    shutil.copy(STARTER_FILE, LIBRARY_FILE)
    st.rerun()
