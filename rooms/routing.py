from django.urls import re_path
from .consumers import BoardConsumer

websocket_urlpatterns = [
    re_path(r"ws/board/(?P<room>\w+)/$", BoardConsumer.as_asgi()),
]

