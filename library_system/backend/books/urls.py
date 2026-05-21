"""books/urls.py"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CategoryViewSet, PublisherViewSet, AuthorViewSet, BookViewSet, BookCopyViewSet

router = DefaultRouter()
router.register('books',       BookViewSet,      basename='book')
router.register('book-copies', BookCopyViewSet,  basename='book-copy')
router.register('categories',  CategoryViewSet,  basename='category')
router.register('publishers',  PublisherViewSet, basename='publisher')
router.register('authors',     AuthorViewSet,    basename='author')

urlpatterns = [path('', include(router.urls))]
