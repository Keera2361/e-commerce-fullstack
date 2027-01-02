from django.shortcuts import render
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from django.db import transaction
from django.utils import timezone
from datetime import datetime
from decimal import Decimal, InvalidOperation

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework import status

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Product, Order, OrderItem, ShippingAddress
from .serializers import ProductSerializer, UserSerializer, UserSerializerWithToken, OrderSerializer


# ===== Custom JWT Token =====

class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)

        serializer = UserSerializerWithToken(self.user).data
        for k, v in dict(serializer).items():
            data[k] = v

        return data


class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer


# ===== Product Views =====

@api_view(['GET'])
def getRoutes(request):
    routes = [{
        "products": '/api/products/',
        "product": "/api/product/<id>",
        "login": "/api/users/login/",
        "signup": "/api/users/signup/",
        "profile": "/api/users/profile/",
    }]
    return Response(routes)


@api_view(['GET'])
def getProducts(request):
    products = Product.objects.all()
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def getProduct(request, pk):
    try:
        product = Product.objects.get(_id=pk)
        serializer = ProductSerializer(product, many=False)
        return Response(serializer.data)
    except Product.DoesNotExist:
        return Response({'detail': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)


# ===== Admin Product CRUD =====

@api_view(['POST'])
@permission_classes([IsAdminUser])
def createProduct(request):
    user = request.user
    product = Product.objects.create(
        user=user,
        name='Sample Name',
        price=0,
        brand='Sample Brand',
        countInStock=0,
        category='Sample Category',
        description='',
    )
    serializer = ProductSerializer(product, many=False)
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAdminUser])
def updateProduct(request, pk):
    data = request.data
    try:
        product = Product.objects.get(_id=pk)
    except Product.DoesNotExist:
        return Response({'detail': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

    product.name = data.get('name', product.name)
    product.price = data.get('price', product.price)
    product.brand = data.get('brand', product.brand)
    product.countInStock = data.get('countInStock', product.countInStock)
    product.category = data.get('category', product.category)
    product.description = data.get('description', product.description)
    product.save()

    serializer = ProductSerializer(product, many=False)
    return Response(serializer.data)


@api_view(['DELETE'])
@permission_classes([IsAdminUser])
def deleteProduct(request, pk):
    try:
        product = Product.objects.get(_id=pk)
    except Product.DoesNotExist:
        return Response({'detail': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

    product.delete()
    return Response('Product Deleted')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def uploadImage(request, pk):
    try:
        product = Product.objects.get(_id=pk)
    except Product.DoesNotExist:
        return Response({'detail': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

    product.image = request.FILES.get('image')
    product.save()

    return Response('Image was uploaded')


# ===== User Views =====

@api_view(['POST'])
def registerUser(request):
    data = request.data

    try:
        # Check if user already exists
        if User.objects.filter(email=data['email']).exists():
            return Response(
                {'detail': 'User with this email already exists'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = User.objects.create(
            first_name=data['first_name'],
            last_name=data['last_name'],
            username=data['email'],
            email=data['email'],
            password=make_password(data['password']),
            is_active=True  # Account is active immediately, no email verification needed
        )

        return Response({
            'detail': 'Registration successful! You can now login to your account.'
        }, status=status.HTTP_201_CREATED)

    except KeyError as e:
        return Response(
            {'detail': f'Missing required field: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        return Response(
            {'detail': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getUserProfile(request):
    user = request.user
    serializer = UserSerializer(user, many=False)
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def updateUserProfile(request):
    user = request.user
    data = request.data

    user.first_name = data.get('first_name', user.first_name)
    user.last_name = data.get('last_name', user.last_name)
    user.email = data.get('email', user.email)
    user.username = data.get('email', user.username)

    if data.get('password', '') != '':
        user.password = make_password(data['password'])

    user.save()

    serializer = UserSerializerWithToken(user, many=False)
    return Response(serializer.data)


# ===== Admin User CRUD =====

@api_view(['GET'])
@permission_classes([IsAdminUser])
def getUsers(request):
    users = User.objects.all()
    serializer = UserSerializer(users, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAdminUser])
def getUserById(request, pk):
    try:
        user = User.objects.get(id=pk)
    except User.DoesNotExist:
        return Response({'detail': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

    serializer = UserSerializer(user, many=False)
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAdminUser])
def updateUser(request, pk):
    try:
        user = User.objects.get(id=pk)
    except User.DoesNotExist:
        return Response({'detail': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

    data = request.data

    user.first_name = data.get('first_name', user.first_name)
    user.last_name = data.get('last_name', user.last_name)
    user.email = data.get('email', user.email)
    user.username = data.get('email', user.username)
    user.is_staff = data.get('isAdmin', user.is_staff)

    user.save()

    serializer = UserSerializer(user, many=False)
    return Response(serializer.data)


@api_view(['DELETE'])
@permission_classes([IsAdminUser])
def deleteUser(request, pk):
    try:
        user = User.objects.get(id=pk)
    except User.DoesNotExist:
        return Response({'detail': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

    user.delete()
    return Response('User was deleted')


# ===== Order Views =====

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def addOrderItems(request):
    user = request.user
    data = request.data

    orderItems = data.get('orderItems', [])

    if not orderItems or len(orderItems) == 0:
        return Response({'detail': 'No Order Items'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        with transaction.atomic():
            calculated_items_price = Decimal('0')
            prepared_items = []

            for i in orderItems:
                product_id = i.get('product')
                if product_id is None:
                    return Response({'detail': 'Invalid order item'}, status=status.HTTP_400_BAD_REQUEST)

                try:
                    qty = int(i.get('qty', 1))
                except (TypeError, ValueError):
                    return Response({'detail': 'Invalid item quantity'}, status=status.HTTP_400_BAD_REQUEST)

                if qty < 1:
                    return Response({'detail': 'Invalid item quantity'}, status=status.HTTP_400_BAD_REQUEST)

                try:
                    product = Product.objects.select_for_update().get(_id=product_id)
                except Product.DoesNotExist:
                    return Response({'detail': f'Product {product_id} does not exist'}, status=status.HTTP_400_BAD_REQUEST)

                if product.price is None:
                    return Response({'detail': f'Product {product_id} has no valid price'}, status=status.HTTP_400_BAD_REQUEST)

                available_stock = product.countInStock or 0
                if qty > available_stock:
                    return Response({'detail': f'Not enough stock for product {product_id}'}, status=status.HTTP_400_BAD_REQUEST)

                unit_price = Decimal(str(product.price))
                calculated_items_price += unit_price * qty
                prepared_items.append((product, qty, unit_price))

            shipping_price = Decimal('0') if calculated_items_price > Decimal('500') else Decimal('50')
            tax_price = (calculated_items_price * Decimal('0.18')).quantize(Decimal('0.01'))
            total_price = (calculated_items_price + shipping_price + tax_price).quantize(Decimal('0.01'))

            order = Order.objects.create(
                user=user,
                paymentMethod=data.get('paymentMethod', ''),
                taxPrice=tax_price,
                shippingPrice=shipping_price,
                totalPrice=total_price,
            )

            shipping = data.get('shippingAddress', {})
            ShippingAddress.objects.create(
                order=order,
                address=shipping.get('address', ''),
                city=shipping.get('city', ''),
                postalCode=shipping.get('postalCode', ''),
                country=shipping.get('country', ''),
            )

            for product, qty, unit_price in prepared_items:
                OrderItem.objects.create(
                    product=product,
                    order=order,
                    name=product.name,
                    qty=qty,
                    price=unit_price,
                    image=product.image.url if product.image else '',
                )
                product.countInStock = (product.countInStock or 0) - qty
                product.save(update_fields=['countInStock'])
    except InvalidOperation:
        return Response({'detail': 'Invalid product price'}, status=status.HTTP_400_BAD_REQUEST)

    serializer = OrderSerializer(order, many=False)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getMyOrders(request):
    user = request.user
    orders = user.order_set.all()
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAdminUser])
def getOrders(request):
    orders = Order.objects.all()
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getOrderById(request, pk):
    user = request.user

    try:
        order = Order.objects.get(_id=pk)
    except Order.DoesNotExist:
        return Response({'detail': 'Order does not exist'}, status=status.HTTP_404_NOT_FOUND)

    if user.is_staff or order.user == user:
        serializer = OrderSerializer(order, many=False)
        return Response(serializer.data)
    else:
        return Response({'detail': 'Not authorized to view this order'}, status=status.HTTP_403_FORBIDDEN)


@api_view(['PUT'])
@permission_classes([IsAdminUser])
def updateOrderToPaid(request, pk):
    try:
        order = Order.objects.get(_id=pk)
    except Order.DoesNotExist:
        return Response({'detail': 'Order does not exist'}, status=status.HTTP_404_NOT_FOUND)

    if order.isPaid:
        return Response('Order is already paid')

    order.isPaid = True
    order.paidAt = timezone.now()
    order.save(update_fields=['isPaid', 'paidAt'])

    return Response('Order was paid')


@api_view(['PUT'])
@permission_classes([IsAdminUser])
def updateOrderToDelivered(request, pk):
    try:
        order = Order.objects.get(_id=pk)
    except Order.DoesNotExist:
        return Response({'detail': 'Order does not exist'}, status=status.HTTP_404_NOT_FOUND)

    order.isDelivered = True
    order.deliveredAt = datetime.now()
    order.save()

    return Response('Order was delivered')