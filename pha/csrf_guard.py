# -*- coding: utf-8 -*-
"""CSRF cho endpoint DÙNG CHUNG: cron/agent gọi bằng KHOÁ + quản lý bấm nút trên web.

Endpoint loại này giữ @csrf_exempt để cron/agent (không có cookie, không có token CSRF)
vẫn gọi được bằng khoá như cũ. Nhưng khi KHÔNG có khoá đúng mà chỉ dựa vào cookie phiên
đăng nhập, web lạ có thể khiến trình duyệt của quản lý gọi hộ (kể cả bằng GET qua thẻ
<img>). Nên nhánh "phiên đăng nhập" bắt buộc: POST + token CSRF hợp lệ (header X-CSRFToken
hoặc field csrfmiddlewaretoken) — kiểm bằng chính CsrfViewMiddleware của Django.
"""
from django.http import JsonResponse
from django.middleware.csrf import CsrfViewMiddleware


def _noop(request):
    """get_response giả cho middleware: chỉ dùng process_view, không bao giờ gọi tới."""
    return None


def session_post_guard(request):
    """Nhánh phiên đăng nhập: trả None nếu là POST có CSRF hợp lệ; ngược lại trả response lỗi."""
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Cần POST (bấm nút trên trang quản lý).'},
                            status=405)
    # callback=None -> không có cờ csrf_exempt -> middleware kiểm Origin/Referer + token như thường.
    return CsrfViewMiddleware(_noop).process_view(request, None, (), {})
