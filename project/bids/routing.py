from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r"ws/lots/(?P<lot_code>[^/]+)/$", consumers.LotConsumer.as_asgi()),
    re_path(r"ws/catalogue/$", consumers.CatalogConsumer.as_asgi()),
]
