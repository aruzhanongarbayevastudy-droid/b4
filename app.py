from pathlib import Path

from werkzeug.serving import run_simple
from werkzeug.wrappers import Request, Response
from werkzeug.utils import redirect

from jinja2 import (
    Environment,
    FileSystemLoader,
    select_autoescape
)

from models import Book, db, init_db


env = Environment(
    loader=FileSystemLoader(
        Path(__file__).parent / "templates"
    ),
    autoescape=select_autoescape(["html"])
)


def render_template(template_name, **context):
    template = env.get_template(template_name)

    return Response(
        template.render(**context),
        content_type="text/html; charset=utf-8"
    )


@Request.application
def application(request):
    path = request.path
    method = request.method

    with db.connection_context():

        if path == "/" and method == "GET":
            return redirect("/books")

        # READ: список книг
        if path == "/books" and method == "GET":

            try:
                page = int(request.args.get("page", 1))
            except ValueError:
                return Response("Invalid page", status=400)

            if page < 1:
                return Response("Invalid page", status=400)

            limit = 10
            total = Book.select().count()

            books = list(
                Book.select()
                .order_by(Book.id)
                .paginate(page, limit)
            )

            return render_template(
                "books.html",
                books=books,
                page=page,
                has_previous=page > 1,
                has_next=page * limit < total
            )

        # CREATE: форма создания
        if path == "/books/new" and method == "GET":
            return render_template("book_new.html")

        # CREATE: сохранение книги
        if path == "/books" and method == "POST":

            title = request.form.get("title", "").strip()
            author = request.form.get("author", "").strip()
            genre = request.form.get("genre", "").strip()

            try:
                year = int(request.form.get("year", ""))
                total_pages = int(
                    request.form.get("total_pages", "")
                )
            except ValueError:
                return Response("Invalid data", status=400)

            if not title or not author or not genre:
                return Response("Invalid data", status=400)

            if not 1 <= year <= 9999:
                return Response("Invalid year", status=400)

            if not 1 <= total_pages <= 1000000:
                return Response("Invalid pages", status=400)

            book = Book(
                title=title,
                author=author,
                year=year,
                total_pages=total_pages,
                genre=genre
            )

            book.save()

            return redirect("/books", code=303)

        # READ: детальная информация
        if path.startswith("/books/") and method == "GET":

            book_id = path.split("/")[-1]

            if not book_id.isascii() or not book_id.isdigit():
                return Response("Not Found", status=404)

            if len(book_id) > 18:
                return Response("Not Found", status=404)

            book = Book.get_or_none(
                Book.id == int(book_id)
            )

            if book is None:
                return Response("Not Found", status=404)

            return render_template(
                "book_detail.html",
                book=book
            )

        return Response("Not Found", status=404)


if __name__ == "__main__":
    init_db()
    run_simple("localhost", 8000, application)