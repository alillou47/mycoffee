from rest_framework import serializers

from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    photo = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price', 'is_active', 'photo']

    def get_photo(self, obj):
        return obj.photo.url if obj.photo else None
