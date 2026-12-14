from sqlalchemy import create_engine, String, ForeignKey, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session

# SQLite ფაილი პროექტის საქაღალდეში. PostgreSQL-ისთვის აქ შეცვალეთ მისამართი, მაგ.:
# "postgresql+psycopg2://postgres:პაროლი@localhost:5432/lesson35"
DATABASE_URL = "sqlite:///authors.db"


class Base(DeclarativeBase):
    pass


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)

    books: Mapped[list["Book"]] = relationship(back_populates="author")


class Book(Base):
    __tablename__ = "library_books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    year: Mapped[int]
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))

    author: Mapped["Author"] = relationship(back_populates="books")


def print_report(session):
    """ავტორები სახელით; თითოეულის წიგნების რაოდენობა და სათაურები ანბანურად."""
    authors = session.scalars(select(Author).order_by(Author.name)).all()

    for author in authors:
        titles = sorted(book.title for book in author.books)
        print(f"{author.name} ({len(titles)}): {titles}")

    without_books = [author.name for author in authors if not author.books]
    print("წიგნის გარეშე:", without_books)


def books_of(session, author_name):
    """join-ით პოულობს ავტორის წიგნებს წლის ზრდადობით."""
    query = (
        select(Book)
        .join(Book.author)
        .where(Author.name == author_name)
        .order_by(Book.year)
    )
    return [f"{book.title} ({book.year})" for book in session.scalars(query)]


engine = create_engine(DATABASE_URL)

# ყოველი გაშვებისას ცხრილებს თავიდან ვქმნით, რომ შედეგი ყოველთვის ერთნაირი იყოს
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

with Session(engine) as session:
    amirejibi = Author(name="ჭაბუა ამირეჯიბი")
    gamsakhurdia = Author(name="კონსტანტინე გამსახურდია")
    javakhishvili = Author(name="მიხეილ ჯავახიშვილი")

    # წიგნებს ავტორებს relationship-ით ვაბამთ — author_id-ს ხელით არ ვწერთ
    amirejibi.books = [
        Book(title="დათა თუთაშხია", year=1975),
        Book(title="გორა მბორგალი", year=1994),
    ]
    jako = Book(title="ჯაყოს ხიზნები", year=1925)
    gamsakhurdia.books = [
        Book(title="მთვარის მოტაცება", year=1935),
        jako,  # შეცდომით
    ]

    session.add_all([amirejibi, gamsakhurdia, javakhishvili])
    session.commit()

    print_report(session)
    print("ამირეჯიბი:", books_of(session, "ჭაბუა ამირეჯიბი"))

    # შეცდომის გასწორება — ერთი მინიჭებით
    jako.author = javakhishvili
    session.commit()

    print("--- გასწორების შემდეგ ---")
    print_report(session)
