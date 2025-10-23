from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculation = Calculation.objects.create(
            num1=10.0,
            num2=5.0,
            operation='add',
            result=15.0
        )
            
    def test_serializer_valid_data(self):
        data = {
            'num1': 20.0,
            'num2': 10.0,
            'operation': 'subtract'
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        

    def test_serializer_invalid_data_missing_field(self):
        data = {
            'num1': 20.0,
            'operation': 'subtract'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('num2', serializer.errors)

    def test_serializer_invalid_data_division_by_zero(self):
        data = {
            'num1': 20.0,
            'num2': 0.0,
            'operation': 'divide'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)
        self.assertEqual(serializer.errors['non_field_errors'][0], "Cannot divide by zero.")

    def test_serializer_read_only_fields(self):
        data = {
            'id': 999,  # Attempt to set a read-only field
            'num1': 20.0,
            'num2': 10.0,
            'operation': 'subtract',
            'result': 500, # try to set result, will not work
            'timestamp': '2023-10-26T10:00:00Z' # try to set timestamp, will not work
        }
        serializer = CalculationSerializer(instance=self.calculation, data=data) # use instance to ensure that updating occurs

        self.assertTrue(serializer.is_valid())
        updated_calculation = serializer.save() # save after validation to trigger update
        self.assertNotEqual(updated_calculation.id, 999)
        self.assertNotEqual(updated_calculation.result, 500)