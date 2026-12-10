import json
from channels.generic.websocket import AsyncWebsocketConsumer


class LotConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for live lot detail bid updates and countdown sync."""

    async def connect(self):
        raw_code = self.scope["url_route"]["kwargs"]["lot_code"]
        safe_code = "".join(c if c.isalnum() or c in "-_" else "_" for c in raw_code)
        self.group_name = f"lot_{safe_code}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def bid_update(self, event):
        await self.send(text_data=json.dumps(event["payload"]))


class CatalogConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for live catalog cards updates."""

    async def connect(self):
        self.group_name = "auction_catalog"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def catalog_update(self, event):
        await self.send(text_data=json.dumps(event["payload"]))
