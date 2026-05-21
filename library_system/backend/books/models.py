"""
books/models.py
Matches Oracle tables: categories, publishers, authors, books, book_copies, book_authors
"""
from django.db import models


class Category(models.Model):
    category_id   = models.AutoField(primary_key=True)
    category_name = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table           = 'categories'
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.category_name


class Publisher(models.Model):
    publisher_id   = models.AutoField(primary_key=True)
    publisher_name = models.CharField(max_length=150)
    address        = models.CharField(max_length=300, blank=True, null=True)

    class Meta:
        db_table = 'publishers'

    def __str__(self):
        return self.publisher_name


class Author(models.Model):
    author_id   = models.AutoField(primary_key=True)
    author_name = models.CharField(max_length=100)
    country     = models.CharField(max_length=80, blank=True, null=True)

    class Meta:
        db_table = 'authors'

    def __str__(self):
        return self.author_name


class Book(models.Model):
    book_id        = models.AutoField(primary_key=True)
    title          = models.CharField(max_length=255)
    isbn           = models.CharField(max_length=30, unique=True, blank=True, null=True)
    publish_year   = models.IntegerField(blank=True, null=True)
    category       = models.ForeignKey(Category,  on_delete=models.PROTECT, db_column='category_id')
    publisher      = models.ForeignKey(Publisher, on_delete=models.PROTECT, db_column='publisher_id')
    shelf_location = models.CharField(max_length=50, blank=True, null=True)
    book_cover     = models.CharField(max_length=500, blank=True, null=True)   # ← NEW in updated schema
    authors        = models.ManyToManyField(Author, through='BookAuthor', related_name='books')
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'books'

    def __str__(self):
        return self.title

    @property
    def available_copies(self):
        return self.copies.filter(status='available').count()

    @property
    def total_copies(self):
        return self.copies.count()


class BookAuthor(models.Model):
    book   = models.ForeignKey(Book,   on_delete=models.CASCADE, db_column='book_id')
    author = models.ForeignKey(Author, on_delete=models.CASCADE, db_column='author_id')

    class Meta:
        db_table        = 'book_authors'
        unique_together = ('book', 'author')


class BookCopy(models.Model):
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('borrowed',  'Borrowed'),
        ('lost',      'Lost'),
        ('damaged',   'Damaged'),
    ]
    copy_id    = models.AutoField(primary_key=True)
    book       = models.ForeignKey(Book, on_delete=models.CASCADE, db_column='book_id', related_name='copies')
    barcode    = models.CharField(max_length=50, unique=True)
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'book_copies'

    def __str__(self):
        return f"[{self.barcode}] {self.book.title}"
