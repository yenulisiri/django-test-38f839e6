import time
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json
from django.utils import timezone


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')
        self.calculation_detail_url = lambda pk: reverse('calculation-detail', kwargs={'pk': pk})


    def test_calculator_api_view_post_add(self):
        data = {'num1': 12.34, 'num2': 56.78, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(float(response.data['result']), 69.12) # Use float() to convert

    def test_calculator_api_view_post_subtract(self):
        data = {'num1': 10.5, 'num2': 3.2, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(float(response.data['result']), 7.3) # Use float() to convert

        data = {'num1': -5.0, 'num2': 2.5, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(float(response.data['result']), -7.5) # Use float() to convert

        data = {'num1': 7.0, 'num2': 7.0, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(float(response.data['result']), 0.0) # Use float() to convert


    def test_calculator_api_view_post_multiply(self):
        data = {'num1': 2.5, 'num2': 3.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(float(response.data['result']), 7.5)

        data = {'num1': -1.5, 'num2': 0.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(float(response.data['result']), 0.0)


    def test_calculator_api_view_post_add_precision(self):
        data = {'num1': 123.456, 'num2': -78.9, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(float(response.data['result']), 44.556)

    def test_calculator_api_view_post_invalid_operation(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'invalid'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Invalid operation.", response.data['error'])


    def test_calculator_api_view_post_missing_operand(self):
        data = {'num1': 5.5, 'operation': 'add'}  # Missing num2
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)  # or assertIn("This field is required.", response.data['num2'][0])

    def test_calculator_api_view_post_non_numeric_operand(self):
        data = {'num1': 'invalid_string', 'num2': 10.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)  #or  assertIn("A valid number is required.", response.data['num1'][0])
        

    def test_calculator_api_view_post_divide_by_zero_view(self):
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Cannot divide by zero.", response.data['error'])

    def test_calculator_api_view_get(self):
        Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(float(response.data[0]['num1']), 10.0)
        self.assertEqual(float(response.data[0]['num2']), 5.0)
        self.assertEqual(response.data[0]['operation'], 'add')
        self.assertEqual(float(response.data[0]['result']), 15.0)

    def test_calculation_detail_api_view_get_existing(self):
        calculation = Calculation.objects.create(num1=20.0, num2=10.0, operation='subtract', result=10.0)
        url = self.calculation_detail_url(calculation.pk)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(float(response.data['num1']), 20.0)
        self.assertEqual(float(response.data['num2']), 10.0)
        self.assertEqual(response.data['operation'], 'subtract')
        self.assertEqual(float(response.data['result']), 10.0)

    def test_calculation_detail_api_view_get_non_existing(self):
        url = self.calculation_detail_url(999)  # Non-existing PK
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_calculation_detail_api_view_delete_existing(self):
        calculation = Calculation.objects.create(num1=20.0, num2=10.0, operation='subtract', result=10.0)
        url = self.calculation_detail_url(calculation.pk)
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_calculation_detail_api_view_delete_non_existing(self):
        url = self.calculation_detail_url(999)  # Non-existing PK
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


    def test_performance_addition_within_time_limit(self):
        start_time = time.time()
        data = {'num1': 100, 'num2': 250, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        end_time = time.time()

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(float(response.data['result']), 350.0) #Use float() to convert
        execution_time_ms = (end_time - start_time) * 1000
        self.assertLessEqual(execution_time_ms, 1000)

    def test_division_by_zero_handled_gracefully(self):
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Cannot divide by zero.", response.data['error'])
        data = {'num1': 5.0, 'num2': 2.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)