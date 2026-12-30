#from fastapi import Path :(get) url path params, Query :(get) url query params ==> not used anymore, will do them with pydentic Field
from fastapi import FastAPI, HTTPException, Path, Query # Path and Query will be only used with path/query params in 'GET' method. POST method e pydentic Field
from pydantic import BaseModel, Field
from typing import Literal, Annotated #, Optional
# from fastapi.responses import JSONResponse

import json # to read json file

from typing import Optional
app = FastAPI() # my fastapi app obj

# Utilities Func:
def load_books():
    with open('books.json', 'r') as f:
        books = json.load(f)
    return books
def save_books(books):
    with open('books.json', 'w') as f:  # replaces
        json.dump(books, f)

# Pydentic Tables (schema/validation):
# for POST
class Book(BaseModel):
    # Field(..., ) the 'Required' filed is redundent since no default value is declared here anyway, so its already a required field. 
    # only when Field(,, default=None) then its Optional
    book_id : Annotated[int, Field(..., description="Unique Book ID", examples=[2])]
    title : Annotated[str, Field(..., description='Title of the book', examples=['The Alchemist'])] 
    author : Annotated[str, Field(..., description='Author of the book', examples=['Paulo Coelho', 'Mr. X'])]
    genre : Annotated[Literal["fiction", "science", "history", "biography"], Field(..., description='Genre of the book', examples=['fiction'])]
    pages : Annotated[int, Field(..., gt=0, description='Number of pages in the book', examples=[208])]
    rating : Annotated[float, Field(..., ge=0, le=5, description='Book rating from 0 to 5', examples=[4.5])]

# for PUT (update)
class BookUpdate(BaseModel):
    # Field(..., ) the 'Required' filed is redundent since no default value is declared here anyway, so its already a required field. 
    # only when Field(,, default=None) then its Optional
    title : Annotated[Optional[str], Field(default=None, description='Title of the book', examples=['The Alchemist'])] 
    author : Annotated[Optional[str], Field(default=None, description='Author of the book', examples=['Paulo Coelho', 'Mr. X'])]
    genre : Annotated[Optional[Literal["fiction", "science", "history", "biography"]], Field(default=None, description='Genre of the book', examples=['fiction'])]
    pages : Annotated[Optional[int], Field(default=None, gt=0, description='Number of pages in the book', examples=[208])]
    rating : Annotated[Optional[float], Field(default=None, ge=0, le=5, description='Book rating from 0 to 5', examples=[4.5])]

# API Endpoints:-
@app.get('/')
def api_root():
    return {'Title' : 'Books library Management API', 'details' : 'This API lets you see and manage books in the inventory. books are stored as raw json file.'}

@app.get('/books')
def books_list():
    return load_books()

@app.get('/books/sort', status_code=200)
def books_sort(sort_by :str = Query(
                                    ...,    # required parameter!!! ...user ja input dibe tai!
                                    description='Sorts the list on different columns', 
                                    examples=['author', 'pages', 'rating', 'etc']
                                ),
                order :str = Query(
                                    'asc',  # default value! so not required!
                                    description='Sort order: asc or desc', 
                                    examples=['asc', 'desc']
                                )
            ):
    """MyNote:
    Route order conflict: 
    Because you already defined @app.get('/books/{book_id}'), 
    FastAPI will treat ('/books/sort') as a {book_id} if /books/sort is placed below it, 
    Which will return a 422 Unprocessable Entity error (because "sort" is not an integer). 
    
    Solution: You must place @app.get('/books/sort') above @app.get('/books/{book_id}').
    """
    valid_fields = ["book_id", "title", "author", "genre", "pages", "rating"]
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f'Bad Request! sort field {sort_by} dont exist')
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail='Bad Request! Choose between asc/desc')

    books = load_books()
    # sorted_books = sorted(books, key=lambda x: x[sort_by], reverse=(order == 'desc')) # non distructive.
    books.sort(key= (lambda x: x[sort_by]), reverse = (order=='desc')) # distructive. In-place sort!
    return {'message':'Successfully sorted', 'data': books}

@app.get('/books/{book_id}')
def get_book(book_id :int=Path(..., description='Get a single book by its book_id', examples=[2,3])):
    books = load_books()

    book = next((book for book in books if book['book_id'] == book_id), None)   #next(condtion, default_val) || but, its better to save data in json like {id:{..all..}, id:{..all..}}.. this is fast.
    if book is None:
        raise HTTPException(status_code=404, detail='Book id dont exist!')
    return book


@app.post('/create_books', status_code=201)     # JSONResponse library lagbe na, jodi ekhane return status code likhe dei.
def create_books(book :Book):   # book variable (pydentic class 'Book') will be the Payload for API request.
    books = load_books()
    if any(b["book_id"] == book.book_id for b in books):        # if next((b for b in books if b['book_id'] == book.book_id), None) is not None:
        raise HTTPException(status_code=400, detail=f'Book ID:{book.book_id} already exists')
    books.append(book.model_dump()) # pydentic model to universal dictionary convertion auto.
    save_books(books)

    # return JSONResponse(status_code=201, content={'message':'Successfully Entitled', 'book_details': book.model_dump()})                  # return er success status_code ta direct app.post('/route', < _ekhane likhe dewa jay_ >) then, return e only msg dict.
    return {
        'message':'Successfully Entitled', 
        'book_details': book.model_dump()
    }

@app.post('/edit/{book_id}', status_code=200)     # JSONResponse library lagbe na, jodi ekhane return status code likhe dei.
def update_books(book :BookUpdate, book_id: int=Path(..., description='Get a single book by its book_id', examples=[2,3])):   # book variable (pydentic class 'Book') will be the Payload for API request.
    books = load_books()
    if any(b["book_id"] != book_id for b in books):        # if next((b for b in books if b['book_id'] == book.book_id), None) is not None:
        raise HTTPException(status_code=400, detail=f'Book ID:{book_id} dont exists')
    books["book_id"].update(book.model_dump(exclude_unset=True)) # pydentic model to universal dictionary convertion auto.
    save_books(books)

    # return JSONResponse(status_code=201, content={'message':'Successfully Entitled', 'book_details': book.model_dump()})                  # return er success status_code ta direct app.post('/route', < _ekhane likhe dewa jay_ >) then, return e only msg dict.
    return {
        'message':'Successfully Updated', 
        'book_details': book.model_dump()
    }