"""동봉한 파일을 읽는 Scrapy 예제 설정."""

BOT_NAME = "contractCodeGetter"
SPIDER_MODULES = ["contractCodeGetter.spiders"]
DOWNLOAD_HANDLERS = {"http": None, "https": None}
TELNETCONSOLE_ENABLED = False
FEED_EXPORT_ENCODING = "utf-8"
