class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        print(f"[MIDDLEWARE] {request.method} {request.path}")
        print(f"[MIDDLEWARE] Full URL: {request.build_absolute_uri()}")
        print(f"[MIDDLEWARE] Content-Type: {request.content_type}")
        print(f"[MIDDLEWARE] Host: {request.get_host()}")
        if request.method == 'POST':
            try:
                body_length = len(request.body) if hasattr(request, 'body') and request.body else 0
                print(f"[MIDDLEWARE] POST request - Body length: {body_length}")
                if '/auth/' in request.path:
                    try:
                        import json
                        if request.body:
                            body_str = request.body.decode('utf-8') if isinstance(request.body, bytes) else str(request.body)
                            print(f"[MIDDLEWARE] POST body preview: {body_str[:200]}")  # First 200 chars
                    except Exception as e:
                        print(f"[MIDDLEWARE] Could not decode body: {e}")
            except Exception as e:
                print(f"[MIDDLEWARE] POST request error: {e}")
        
        response = self.get_response(request)
        
        origin = request.META.get('HTTP_ORIGIN', '')
        if origin:
            response['Access-Control-Allow-Origin'] = origin
        else:
            # Fallback to * only if no origin (shouldn't happen in browser requests)
            response['Access-Control-Allow-Origin'] = '*'
        response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Requested-With'
        response['Access-Control-Allow-Credentials'] = 'true'
        if request.method == 'OPTIONS':
            response['Access-Control-Max-Age'] = '86400'
        
        # Log response headers for debugging
        if '/api/auth/' in request.path:
            cors_headers = {k: v for k, v in response.items() if 'access-control' in k.lower()}
            print(f"[MIDDLEWARE] CORS headers in response: {cors_headers}")
        
        print(f"[MIDDLEWARE] Response status: {response.status_code}")
        return response

