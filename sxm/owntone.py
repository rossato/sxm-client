import asyncio
import logging
from typing import Any
from urllib.parse import urljoin
import httpx
from sxm.models import XMLiveChannel

class OwntoneUpdater:
    def __init__(self, url):
        self._now_playing_url = urljoin(url, "api/queue/items/now_playing")
        self._log = logging.getLogger(__file__)
        self._client = httpx.AsyncClient()

    async def _doPut(self, params):
        await self._client.put(self._now_playing_url, params=params)        

    def updateHandler(self, live_channel_raw: dict[str, Any]) -> None:
        """Handle a channel update event."""
        live_data = XMLiveChannel.from_dict(live_channel_raw)

        self._log.info(f"Got update for SiriusXM channel {live_data.id}")
        latest_cut_marker = live_data.get_latest_cut()

        if latest_cut_marker:
            latest_cut = latest_cut_marker.cut
            title = latest_cut.title
            artist = ", ".join([a.name for a in latest_cut.artists])
            self._log.info(f"Now playing: {artist} - {title}")

            params = {'title': title, 'artist': artist}
            # Owntone blocks while retrieving the stream for the first time, this would deadlock/timeout synchronously
            self._task = asyncio.create_task(self._doPut(params)) # Hold a reference to the task to keep it alive
