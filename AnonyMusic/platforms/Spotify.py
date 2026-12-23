import re
import aiohttp
import config

class SpotifyAPI:
    def __init__(self):
        # Updated regex to match standard Spotify links
        self.regex = r"^(https:\/\/open\.spotify\.com\/(track|album|playlist|artist)\/)([a-zA-Z0-9]+)(.*)$"
        self.base_url = "https://apex.spacebilla01.workers.dev"

    async def valid(self, link: str):
        if re.search(self.regex, link):
            return True
        return False

    async def get_data(self, url: str):
        """Helper to fetch data from the Billaspace Gateway"""
        async with aiohttp.ClientSession() as session:
            # The gateway uses /sp?url={spotify_url}
            api_url = f"{self.base_url}/sp?url={url}"
            async with session.get(api_url) as response:
                if response.status == 200:
                    return await response.json()
                return None

    async def track(self, link: str):
        data = await self.get_data(link)
        if not data or data.get("status") != "success":
            return None, None
            
        # The gateway returns processed YouTube details directly
        track_details = {
            "title": data.get("title"),
            "link": data.get("download_url"), # Direct download/stream link
            "vidid": data.get("video_id"),
            "duration_min": data.get("duration"),
            "thumb": data.get("thumbnail"),
        }
        return track_details, data.get("video_id")

    async def playlist(self, url):
        # Note: If the gateway only supports single tracks, 
        # you may need to handle collection parsing differently 
        # or use a loop if the API supports it.
        data = await self.get_data(url)
        if data and "tracks" in data:
            results = [f"{t['name']} {t['artist']}" for t in data["tracks"]]
            return results, data.get("id")
        return [], None

    async def album(self, url):
        data = await self.get_data(url)
        if data and "tracks" in data:
            results = [f"{t['name']} {t['artist']}" for t in data["tracks"]]
            return results, data.get("id")
        return [], None

    async def artist(self, url):
        data = await self.get_data(url)
        if data and "top_tracks" in data:
            results = [f"{t['name']} {t['artist']}" for t in data["top_tracks"]]
            return results, data.get("id")
        return [], None
        results = []
        for item in album["tracks"]["items"]:
            info = item["name"]
            for artist in item["artists"]:
                fetched = f' {artist["name"]}'
                if "Various Artists" not in fetched:
                    info += fetched
            results.append(info)

        return (
            results,
            album_id,
        )

    async def artist(self, url):
        artistinfo = self.spotify.artist(url)
        artist_id = artistinfo["id"]
        results = []
        artisttoptracks = self.spotify.artist_top_tracks(url)
        for item in artisttoptracks["tracks"]:
            info = item["name"]
            for artist in item["artists"]:
                fetched = f' {artist["name"]}'
                if "Various Artists" not in fetched:
                    info += fetched
            results.append(info)

        return results, artist_id
