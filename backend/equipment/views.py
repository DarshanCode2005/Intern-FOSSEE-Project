from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.views import APIView
import pandas as pd
import json
from .models import EquipmentDataset
from .serializers import EquipmentDatasetSerializer
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from io import BytesIO
from django.core.files.base import ContentFile
import os


class FileUploadView(APIView):
    """Handle CSV file upload and process data"""
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = [IsAuthenticated]
    
    def post(self, request, *args, **kwargs):
        if 'file' not in request.FILES:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        file = request.FILES['file']
        
        # Validate file extension
        if not file.name.endswith('.csv'):
            return Response({'error': 'Invalid file type. Please upload a CSV file.'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Read CSV file
            df = pd.read_csv(file)
            
            # Validate required columns
            required_columns = ['Equipment Name', 'Type', 'Flowrate', 'Pressure', 'Temperature']
            if not all(col in df.columns for col in required_columns):
                return Response({
                    'error': f'Missing required columns. Expected: {required_columns}'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Calculate statistics
            total_count = len(df)
            avg_flowrate = df['Flowrate'].mean()
            avg_pressure = df['Pressure'].mean()
            avg_temperature = df['Temperature'].mean()
            type_distribution = df['Type'].value_counts().to_dict()
            
            # Convert DataFrame to JSON for storage
            raw_data = df.to_dict('records')
            
            # Create dataset record associated with current user
            dataset = EquipmentDataset.objects.create(
                user=request.user,
                filename=file.name,
                total_count=total_count,
                avg_flowrate=round(avg_flowrate, 2),
                avg_pressure=round(avg_pressure, 2),
                avg_temperature=round(avg_temperature, 2),
                type_distribution=type_distribution,
                raw_data=raw_data
            )
            
            # Keep only last 5 datasets for this user
            datasets = EquipmentDataset.objects.filter(user=request.user).order_by('-uploaded_at')
            if datasets.count() > 5:
                for old_dataset in datasets[5:]:
                    old_dataset.delete()
            
            # Prepare response
            response_data = {
                'id': dataset.id,
                'filename': dataset.filename,
                'uploaded_at': dataset.uploaded_at.isoformat(),
                'summary': {
                    'total_count': total_count,
                    'avg_flowrate': round(avg_flowrate, 2),
                    'avg_pressure': round(avg_pressure, 2),
                    'avg_temperature': round(avg_temperature, 2),
                    'type_distribution': type_distribution,
                },
                'data': raw_data
            }
            
            return Response(response_data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_summary(request, dataset_id):
    """Get summary statistics for a specific dataset"""
    try:
        dataset = EquipmentDataset.objects.get(id=dataset_id, user=request.user)
        serializer = EquipmentDatasetSerializer(dataset)
        return Response(serializer.data)
    except EquipmentDataset.DoesNotExist:
        return Response({'error': 'Dataset not found or access denied'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_history(request):
    """Get last 5 uploaded datasets for the current user"""
    datasets = EquipmentDataset.objects.filter(user=request.user).order_by('-uploaded_at')[:5]
    serializer = EquipmentDatasetSerializer(datasets, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_dataset_data(request, dataset_id):
    """Get raw data for a specific dataset"""
    try:
        dataset = EquipmentDataset.objects.get(id=dataset_id, user=request.user)
        # Prepare response with the same structure as upload endpoint
        response_data = {
            'id': dataset.id,
            'filename': dataset.filename,
            'uploaded_at': dataset.uploaded_at.isoformat(),
            'summary': {
                'total_count': dataset.total_count,
                'avg_flowrate': dataset.avg_flowrate,
                'avg_pressure': dataset.avg_pressure,
                'avg_temperature': dataset.avg_temperature,
                'type_distribution': dataset.type_distribution,
            },
            'data': dataset.raw_data
        }
        return Response(response_data)
    except EquipmentDataset.DoesNotExist:
        return Response({'error': 'Dataset not found or access denied'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def generate_pdf_report(request, dataset_id):
    """Generate PDF report for a dataset"""
    try:
        dataset = EquipmentDataset.objects.get(id=dataset_id, user=request.user)
        
        # Create PDF buffer
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elements = []
        
        # Define styles
        styles = getSampleStyleSheet()
        title_style = styles['Heading1']
        heading_style = styles['Heading2']
        
        # Title
        title = Paragraph("Chemical Equipment Parameter Report", title_style)
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))
        
        # File information
        info_data = [
            ['Filename:', dataset.filename],
            ['Uploaded At:', dataset.uploaded_at.strftime('%Y-%m-%d %H:%M:%S')],
            ['Total Equipment Count:', str(dataset.total_count)],
        ]
        info_table = Table(info_data, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.grey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (1, 0), (1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(info_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Summary Statistics
        summary_heading = Paragraph("Summary Statistics", heading_style)
        elements.append(summary_heading)
        elements.append(Spacer(1, 0.2*inch))
        
        summary_data = [
            ['Metric', 'Value'],
            ['Average Flowrate', f"{dataset.avg_flowrate} L/min"],
            ['Average Pressure', f"{dataset.avg_pressure} bar"],
            ['Average Temperature', f"{dataset.avg_temperature} °C"],
        ]
        summary_table = Table(summary_data, colWidths=[3*inch, 3*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Equipment Type Distribution
        type_heading = Paragraph("Equipment Type Distribution", heading_style)
        elements.append(type_heading)
        elements.append(Spacer(1, 0.2*inch))
        
        type_data = [['Equipment Type', 'Count']]
        for eq_type, count in dataset.type_distribution.items():
            type_data.append([eq_type, str(count)])
        
        type_table = Table(type_data, colWidths=[3*inch, 3*inch])
        type_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(type_table)
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        
        # Create HTTP response
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="equipment_report_{dataset_id}.pdf"'
        return response
        
    except EquipmentDataset.DoesNotExist:
        return Response({'error': 'Dataset not found'}, status=status.HTTP_404_NOT_FOUND)

