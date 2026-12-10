import wifi
import requests
import secrets
import gc


# -----------------------------
# Configuration
# -----------------------------

URL = (
    "https://real-time-news-data.p.rapidapi.com/"
    "top-headlines?country=US&lang=en"
)

HEADERS = {
    "x-rapidapi-key": secrets.NEWS_RAPIDAPI_KEY,
    "x-rapidapi-host": secrets.NEWS_RAPIDAPI_HOST
}

CHUNK_SIZE = 256
MAX_ARTICLES = 3

TARGET_FIELDS = (
    "title",
    "source_name",
    "published_datetime_utc"
)


# -----------------------------
# News JSON parser
# -----------------------------

class NewsParser:

    def __init__(self):
        self.articles = []

        self.data_array_depth = 0
        self.expecting_data_array = False

        self.in_article = False
        self.article_depth = 0

        self.in_string = False
        self.escape = False
        self.string_buffer = bytearray()

        self.current_key = None
        self.current_article = {}

        self.expecting_value = False
        self.capture_value = False

    def process(self, chunk):

        for byte in chunk:

            # Handle JSON strings
            if self.in_string:

                if self.escape:
                    self.string_buffer.append(byte)
                    self.escape = False

                elif byte == 92:
                    self.string_buffer.append(byte)
                    self.escape = True

                elif byte == 34:
                    self.in_string = False
                    self.finish_string()

                else:
                    self.string_buffer.append(byte)

                continue

            # Handle expected string values
            if self.expecting_value:

                if byte == 34:
                    self.in_string = True
                    self.string_buffer = bytearray()
                    self.capture_value = True
                    self.expecting_value = False
                    continue

                elif byte in (123, 91, 44, 125, 93):
                    self.expecting_value = False

                else:
                    continue

            # Identify the main data array
            if byte == 91:

                if self.expecting_data_array:
                    self.data_array_depth = 1
                    self.expecting_data_array = False

                elif self.data_array_depth > 0:
                    self.data_array_depth += 1

                continue

            if byte == 93 and self.data_array_depth > 0:
                self.data_array_depth -= 1
                continue

            # Identify JSON property names
            if byte == 34:
                self.in_string = True
                self.string_buffer = bytearray()
                continue

            # Handle object beginnings
            if byte == 123:

                if self.in_article:
                    self.article_depth += 1

                elif self.data_array_depth == 1:
                    self.in_article = True
                    self.article_depth = 1
                    self.current_article = {}

                continue

            # Handle object endings
            if byte == 125 and self.in_article:

                self.article_depth -= 1

                if self.article_depth == 0:

                    self.articles.append(self.current_article)
                    self.in_article = False

                    if len(self.articles) >= MAX_ARTICLES:
                        return True

                continue

            # Identify property values
            if byte == 58:

                if self.current_key == "data":
                    self.expecting_data_array = True

                elif (
                    self.in_article
                    and self.current_key in TARGET_FIELDS
                ):
                    self.expecting_value = True

                continue

        return False

    def finish_string(self):

        value = bytes(self.string_buffer)

        if self.capture_value:

            key = self.current_key

            if key in TARGET_FIELDS:

                try:
                    self.current_article[key] = value.decode("utf-8")
                except Exception:
                    self.current_article[key] = ""

            self.capture_value = False
            self.current_key = None

        else:

            try:
                self.current_key = value.decode("utf-8")
            except Exception:
                self.current_key = None


# -----------------------------
# Main program
# -----------------------------

response = None
parser = None

try:

    gc.collect()
    print("Free RAM before request:", gc.mem_free())

    if not wifi.connect():
        raise RuntimeError("Wi-Fi connection failed")

    response = requests.get(URL, headers=HEADERS)

    print("HTTP Status:", response.status_code)

    if response.status_code != 200:
        raise RuntimeError("News API request failed")

    parser = NewsParser()

    print("Reading news stream...")

    while True:

        chunk = response.raw.read(CHUNK_SIZE)

        if not chunk:
            break

        finished = parser.process(chunk)

        del chunk

        if finished:
            break

        gc.collect()

    print("\nTOP THREE HEADLINES")
    print("========================")

    for article in parser.articles:

        print("\nSource:", article.get("source_name", "Unknown"))
        print("Headline:", article.get("title", "Unknown"))
        print(
            "Published:",
            article.get("published_datetime_utc", "Unknown")
        )

    print("\nArticles extracted:", len(parser.articles))

except Exception as e:

    print("News parser failed:", repr(e))

finally:

    if response:
        response.close()

    del parser
    gc.collect()

    print("\nFree RAM after cleanup:", gc.mem_free())
