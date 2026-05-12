import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .ai_engine import analyze_resume


def index(request):
    return render(request, 'analyzer/index.html')


@csrf_exempt
def analyze(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    try:
        body = json.loads(request.body)
        text = body.get('text', '').strip()
        if not text:
            return JsonResponse({'error': 'No resume text provided'}, status=400)
        if len(text) > 10000:
            return JsonResponse({'error': 'Text too long (max 10,000 chars)'}, status=400)
        result = analyze_resume(text)
        return JsonResponse({'success': True, 'data': result})
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'Analysis error: {str(e)}'}, status=500)
