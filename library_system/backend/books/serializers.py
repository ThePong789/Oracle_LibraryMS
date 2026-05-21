"""books/serializers.py"""
from rest_framework import serializers
from .models import Category, Publisher, Author, Book, BookCopy, BookAuthor


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model  = Category
        fields = '__all__'


class PublisherSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Publisher
        fields = '__all__'


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Author
        fields = '__all__'


class BookCopySerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source='book.title', read_only=True)
    book_cover = serializers.CharField(source='book.book_cover', read_only=True)

    class Meta:
        model  = BookCopy
        fields = '__all__'


class BookSerializer(serializers.ModelSerializer):
    category_name    = serializers.CharField(source='category.category_name', read_only=True)
    publisher_name   = serializers.CharField(source='publisher.publisher_name', read_only=True)
    author_names     = serializers.SerializerMethodField()
    available_copies = serializers.IntegerField(read_only=True)
    total_copies     = serializers.IntegerField(read_only=True)
    # Write-only: pass list of author PKs when creating/updating
    author_ids       = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False
    )

    class Meta:
        model  = Book
        fields = [
            'book_id', 'title', 'isbn', 'publish_year',
            'category', 'category_name',
            'publisher', 'publisher_name',
            'shelf_location', 'book_cover',
            'author_names', 'author_ids',
            'available_copies', 'total_copies',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']

    def get_author_names(self, obj):
        return [{'id': a.author_id, 'name': a.author_name} for a in obj.authors.all()]

    def create(self, validated_data):
        author_ids = validated_data.pop('author_ids', [])
        book = Book.objects.create(**validated_data)
        for aid in author_ids:
            BookAuthor.objects.create(book=book, author_id=aid)
        return book

    def update(self, instance, validated_data):
        author_ids = validated_data.pop('author_ids', None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        instance.save()
        if author_ids is not None:
            BookAuthor.objects.filter(book=instance).delete()
            for aid in author_ids:
                BookAuthor.objects.create(book=instance, author_id=aid)
        return instance
