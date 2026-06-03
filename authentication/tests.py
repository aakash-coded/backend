from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from .models import Address, User


class AddressApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='addressuser',
            email='address@example.com',
            password='test-pass-123',
        )
        self.client.force_authenticate(user=self.user)

    def test_user_can_add_update_and_delete_address(self):
        create_response = self.client.post(
            '/api/auth/addresses/',
            {
                'full_name': 'Sri Thanam Papers',
                'phone_number': '+91 8610340098',
                'address_line1': 'Main Road',
                'city': 'Coimbatore',
                'state': 'Tamil Nadu',
                'postal_code': '641001',
            },
            format='json',
        )

        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(create_response.data['is_default'])

        address_id = create_response.data['id']
        update_response = self.client.put(
            f'/api/auth/addresses/{address_id}/',
            {'address_line2': 'Near town hall', 'postal_code': '641002'},
            format='json',
        )

        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(update_response.data['address_line2'], 'Near town hall')
        self.assertEqual(update_response.data['postal_code'], '641002')

        list_response = self.client.get('/api/auth/addresses/')
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_response.data), 1)

        delete_response = self.client.delete(f'/api/auth/addresses/{address_id}/')
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Address.objects.filter(id=address_id).exists())

    def test_user_cannot_access_another_users_address(self):
        other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='test-pass-123',
        )
        address = Address.objects.create(
            user=other_user,
            full_name='Other User',
            address_line1='Other Street',
            city='Chennai',
            postal_code='600001',
        )

        response = self.client.put(
            f'/api/auth/addresses/{address.id}/',
            {'city': 'Coimbatore'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        address.refresh_from_db()
        self.assertEqual(address.city, 'Chennai')
