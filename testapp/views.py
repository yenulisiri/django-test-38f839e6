from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer
from rest_framework.permissions import AllowAny

class CalculatorAPIView(APIView):
    permission_classes = [AllowAny] # AllowAny for simplicity

    def post(self, request):
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            num1 = serializer.validated_data['num1']
            num2 = serializer.validated_data['num2']
            operation = serializer.validated_data['operation']

            try:
                if operation == 'add':
                    result = num1 + num2
                elif operation == 'subtract':
                    result = num1 - num2
                elif operation == 'multiply':
                    result = num1 * num2
                elif operation == 'divide':
                    if num2 == 0:
                        return Response({"error": "Cannot divide by zero."}, status=status.HTTP_400_BAD_REQUEST)
                    result = num1 / num2
                else:
                    return Response({"error": "Invalid operation."}, status=status.HTTP_400_BAD_REQUEST)

                serializer.save(result=result)
                return Response(serializer.data, status=status.HTTP_201_CREATED)

            except Exception as e:
                 return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        calculations = Calculation.objects.all()
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)

class CalculationDetailAPIView(APIView):
    permission_classes = [AllowAny]

    def get_object(self, pk):
        try:
            return Calculation.objects.get(pk=pk)
        except Calculation.DoesNotExist:
            return None

    def get(self, request, pk):
        calculation = self.get_object(pk)
        if calculation:
            serializer = CalculationSerializer(calculation)
            return Response(serializer.data)
        return Response(status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, pk):
        calculation = self.get_object(pk)
        if calculation:
            calculation.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response(status=status.HTTP_404_NOT_FOUND)