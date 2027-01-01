from django.urls import path, re_path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from web.views.index import favicon, frontend_public_file, index

urlpatterns = [
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('favicon.ico', favicon),
    path('yiyi-avatar.png', frontend_public_file, {'filename': 'yiyi-avatar.png'}),

    path('', index),
    # Vue history routes such as /friend/ and /user/account/login/.
    re_path(r'^(?!api/|admin/|static/|media/|assets/).*$', index),
]
