from currency.currency import settings
import scrapy
import redis
import json


class CurrencyV1Spider(scrapy.Spider):
    name = "currency_v1"
    start_urls = ["https://www.nationalbank.kz/ru/exchangerates/ezhednevnye-oficialnye-rynochnye-kursy-valyut"]

    custom_settings = {
        'ROBOTSTXT_OBEY': False,
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    }
    def parse(self, response):
        rows = response.css('table#exchange-table tbody tr')
        self.logger.info(f"Found {len(rows)} rows")
        
        if not rows:
            # Если не найдена таблица с ID, попробуем другой селектор
            rows = response.css('table tbody tr')
            self.logger.info(f"Retry: Found {len(rows)} rows")
        
        with redis.from_url(url=settings.REDIS_URL) as redis_client:
            for row in rows:
                cols = [c.strip() for c in row.css('td::text').getall() if c.strip()]
                
                if len(cols) >= 3:
                    self.logger.info(f"Processing: {cols[0]}")
                    redis_client.set(
                        name=cols[0],
                        value=json.dumps({"pair": cols[1],"value": cols[2]}).encode("utf-8"), 
                        ex=settings.CURRENCY_REDIS_CACHE_TIME_IN_SECONDS,
                    )
