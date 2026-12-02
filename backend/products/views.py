
from django.core.cache import cache
from rest_framework import viewsets
from rest_framework.response import Response

from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = (
        Product.objects.filter(is_active=True)
        .select_related("category")
        .prefetch_related("images")
    )
    serializer_class = ProductSerializer
    lookup_field = "slug"

    def retrieve(self, request, *args, **kwargs):
       
       slug = self.kwargs.get(self.lookup_url_kwarg or self.lookup_field)
       cache_key = f"product:{slug}"

       cached_product = cache.get(cache_key)

       if cached_product is not None:
        return Response(cached_product)
       
       product = self.get_object()
       serializer = self.get_serializer(product)

       cache.set(cache_key, serializer.data, timeout=300)

       return Response(serializer.data)

    def perform_update(self, serializer):
        old_slug = serializer.instance.slug

        serializer.save()

        new_slug = serializer.instance.slug
        cache.delete(f"product:{old_slug}")
        cache.delete(f"product:{new_slug}")

    def perform_destroy(self, instance):
        cache.delete(f"product:{instance.slug}")
        instance.delete()
