import os
import scrapy


class Git1Spider(scrapy.Spider):
    name = "git1"
    allowed_domains = ["github.com"]
    start_urls = ["https://github.com/Yuuki-Okincy"]

    def start_requests(self):
        url = self.start_urls[0]
        cookie = os.environ.get("GITHUB_COOKIE", "")
        if not cookie:
            self.logger.error("请设置环境变量 GITHUB_COOKIE（GitHub 登录 Cookie）")
            return
        cookies = {data.split('=')[0]: data.split('=')[-1] for data in cookie.split('; ')}
        yield scrapy.Request(url=url,
                             callback=self.parse,
                             cookies=cookies)
    def parse(self, response):
       print(response.xpath('/html/head/title/text()').get())
