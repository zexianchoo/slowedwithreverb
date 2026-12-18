# slowedwithreverb

## Supported runtime and secure installation

Use **Python 3.11** (the tested baseline), not macOS's system Python 3.9.
The patched yt-dlp release requires Python 3.11 or newer. Other Python
versions need their own native-wheel and media compatibility validation.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.lock
python -m unittest discover -s tests -v
```

`requirements.txt` lists direct dependencies. `requirements.lock` records the
complete tested dependency graph, including transitive security fixes. When
updating, resolve both files together and audit the full lock with `pip-audit`.
MoviePy 1.x is retained to preserve this application's API. GIF resizing uses
Pillow's current `Resampling.LANCZOS` API instead of MoviePy's removed
`Image.ANTIALIAS` reference. Do not downgrade Pillow to work around that error.
MoviePy 2.2.1 is not a safe drop-in alternative here because its Pillow<12
constraint prevents installation of the required image-decoder security fixes.

FFmpeg is required. The existing title renderer additionally requires
ImageMagick with a working `Palatino-Italic` font and an appropriate local
policy. The offline smoke test stubs only that title renderer, while performing
real GIF decoding/resizing, stereo audio processing and H.264/audio encoding.
External Spotify, GIPHY, YouTube, OAuth, and Redis operations require separately
configured credentials/services and are not exercised by the offline tests.


## If you just want a video created with no uploads nothing i gotchu:

1. Create and activate the Python 3.11 environment above, then install `requirements.lock`.
2. Download ffmpeg
3. Run the following:
``` bash
python main.py -s "<song name>" -g "<path/to/gif>"
```

For example, `python main.py -s "stress relief" -g "media/gifs/ABCD.gif"`
output will be at `media/videos`.

Be sure to include both params!

As always, you can tune the slowed+reverb settings in `constants.py`
--------
# Pipeline:
  1. Tracks songs from a spotify playlist
  2. Downloads the song from youtube with yt-dl (yt-dlp fork)
  3. Slows + Reverbs the song (Pedalboard)
  4. Downloads GIFS from GIPHY
  5. Creates video, overlaying gif with slowed+reverb audio
  6. Uploads video to youtube

### Create your own slowed with reverb videos here!
  - example: https://www.youtube.com/watch?v=SNfFyMW7zak

# PreReqs:

## Getting your `client_secrets.json`
- Please access https://console.cloud.google.com/ to create your credentials and OAuth 2.0 Client IDS.
- Save the `client_secrets.json` to the root directory.

## Create a  `config.env`
```
SPOTIFY_CLIENT_ID = "..."
SPOTIFY_CLIENT_SECRET = "..."
PLAYLIST_ID = "..."
GIPHY_API = "..."
```
-------

# Usage:

1. Run redis-server on local port 6379 (default).
     - DB which handles saving of which gifs and which songs have been downloaded

2. Run main.py `python main.py` with all of the following configured
     - config.env
       - This includes setting up GIPHY api, as well as spotify API
     - client_secrets.json
       - This includes setting up Google Youtube Data API
     - ffmpeg on PATH or in local directory with some edits to code
     - constants.py
       - Change the reverb / slowed settings as you wish!
There will be a one-time (hopefully) manual sign-in at the beginning for Google's authentication.

3. Change the settings in constants.py as you wish! `argparse` will take precedence over `constants.py`.

``` bash
usage: main.py [-h] [--spotify_client SPOTIFY_CLIENT]
               [--spotify_secret SPOTIFY_SECRET] [--playlist_id PLAYLIST_ID]       
               [--giphy_api GIPHY_API] [--timeout TIMEOUT] [--noupload]
               [--song SONG] [--gif GIF]

Slowed with Reverb Pipeline

options:
  -h, --help            show this help message and exit
  --spotify_client SPOTIFY_CLIENT
                        Spotify API's client id
  --spotify_secret SPOTIFY_SECRET
                        Spotify API's client secret
  --playlist_id PLAYLIST_ID
                        Spotify API's playlist ID (e.g. 37i9dQZF1DZ06evO0KmqXv)    
  --giphy_api GIPHY_API
                        GIPHY API's authorization
  --timeout TIMEOUT     Seconds between upload to youtube
  --noupload, -nu       Flag indicating no upload to youtube
  --song SONG, -s SONG  Single song name (make sure to use double quotes for song  
                        names with spaces e.g. "stress relief")
  --gif GIF, -g GIF     Path to gif
```