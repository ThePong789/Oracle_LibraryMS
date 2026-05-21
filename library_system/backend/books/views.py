"""books/views.py"""
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Category, Publisher, Author, Book, BookCopy
from .serializers import (
    CategorySerializer, PublisherSerializer, AuthorSerializer,
    BookSerializer, BookCopySerializer
)
from accounts.permissions import IsStaffOrAdmin


class CategoryViewSet(viewsets.ModelViewSet):
    queryset         = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [IsAuthenticated()]
        return [IsStaffOrAdmin()]


class PublisherViewSet(viewsets.ModelViewSet):
    queryset         = Publisher.objects.all()
    serializer_class = PublisherSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [IsAuthenticated()]
        return [IsStaffOrAdmin()]


class AuthorViewSet(viewsets.ModelViewSet):
    queryset         = Author.objects.all()
    serializer_class = AuthorSerializer
    search_fields    = ['author_name', 'country']

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [IsAuthenticated()]
        return [IsStaffOrAdmin()]


class BookViewSet(viewsets.ModelViewSet):
    queryset         = Book.objects.select_related('category', 'publisher').prefetch_related('authors').all()
    serializer_class = BookSerializer
    filterset_fields = ['category', 'publisher', 'publish_year']
    search_fields    = ['title', 'isbn', 'authors__author_name', 'shelf_location']
    ordering_fields  = ['title', 'publish_year', 'created_at']

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [IsAuthenticated()]
        return [IsStaffOrAdmin()]


class BookCopyViewSet(viewsets.ModelViewSet):
    queryset           = BookCopy.objects.select_related('book').all()
    serializer_class   = BookCopySerializer
    filterset_fields   = ['status', 'book']
    permission_classes = [IsStaffOrAdmin]
