from urllib.parse import urlencode

def search_links(song, artist):
    song, artist = song.strip(), artist.strip()
    if not song or not artist:
        raise ValueError('Enter both the song name and artist.')
    query = f"{song} {artist}"
    return ('https://www.youtube.com/results?' + urlencode({'search_query': query + ' karaoke'}),
            'https://www.google.com/search?' + urlencode({'q': query + ' lyrics'}))
