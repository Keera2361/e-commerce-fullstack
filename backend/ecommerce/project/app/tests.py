from decimal import Decimal

from django.contrib.auth.models import User
from rest_framework.test import APIClient, APITestCase

from .models import Order, Product


class OrderSecurityTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='customer', password='test-password')
        self.admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='test-password',
        )
        self.product = Product.objects.create(
            name='Test Product',
            price=Decimal('100.00'),
            countInStock=5,
        )
        self.client = APIClient()

    def test_order_totals_and_stock_are_calculated_server_side(self):
        self.client.force_authenticate(self.user)
        response = self.client.post('/api/orders/add/', {
            'orderItems': [{'product': self.product._id, 'qty': 2, 'price': '1.00'}],
            'shippingAddress': {'address': '1 Test Street', 'city': 'Test', 'postalCode': '12345', 'country': 'Test'},
            'paymentMethod': 'Test',
            'shippingPrice': '0',
            'taxPrice': '0',
            'totalPrice': '1',
        }, format='json')

        self.assertEqual(response.status_code, 200)
        order = Order.objects.get()
        self.assertEqual(order.taxPrice, Decimal('36.00'))
        self.assertEqual(order.shippingPrice, Decimal('50.00'))
        self.assertEqual(order.totalPrice, Decimal('286.00'))
        self.assertEqual(order.orderitem_set.get().price, Decimal('100.00'))
        self.product.refresh_from_db()
        self.assertEqual(self.product.countInStock, 3)

    def test_order_rejects_quantity_above_stock(self):
        self.client.force_authenticate(self.user)
        response = self.client.post('/api/orders/add/', {
            'orderItems': [{'product': self.product._id, 'qty': 6}],
            'shippingAddress': {},
            'paymentMethod': 'Test',
        }, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertFalse(Order.objects.exists())

    def test_customer_cannot_mark_order_paid(self):
        order = Order.objects.create(user=self.user, totalPrice=Decimal('100.00'))
        self.client.force_authenticate(self.user)

        response = self.client.put(f'/api/orders/{order._id}/pay/')

        self.assertEqual(response.status_code, 403)
        order.refresh_from_db()
        self.assertFalse(order.isPaid)

    def test_admin_can_mark_order_paid_once(self):
        order = Order.objects.create(user=self.user, totalPrice=Decimal('100.00'))
        self.client.force_authenticate(self.admin)

        first_response = self.client.put(f'/api/orders/{order._id}/pay/')
        second_response = self.client.put(f'/api/orders/{order._id}/pay/')

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(second_response.status_code, 200)
        order.refresh_from_db()
        self.assertTrue(order.isPaid)
        self.assertIsNotNone(order.paidAt)
