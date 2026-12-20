import os
import scrapy
import hashlib
import time
import json
import re
import urllib.parse
# 新增：导入csv模块，用于写入文件
import csv
from ..items import TaobaoItem

class TaobaoTrueFinalSpider(scrapy.Spider):
    name = 'taobao_search'
    allowed_domains = ['taobao.com', 'h5api.m.taobao.com']

    # 关闭冗余日志，只显示干净结果
    custom_settings = {
        'DOWNLOAD_DELAY': 1,
        'COOKIES_ENABLED': False,
        'URLLENGTH_LIMIT': 50000,
        'LOG_LEVEL': 'INFO',
        'LOG_FORMAT': '%(message)s',
    }

    # ====================== 你的有效信息 ======================
    token = os.environ.get("TAOBAO_TOKEN", "")
    YOUR_COOKIE = os.environ.get("TAOBAO_COOKIE", "")
    # ========================================================


    appKey = "12574478"
    # CSV文件路径
    csv_file = "taobao_goods.csv"

    def load_keywords(self):
        with open('settings.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        return config.get("keywords",[])

    kw_list = load_keywords(None)


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 初始化：创建CSV文件并写入表头（只执行1次）
        self.init_csv()

    def init_csv(self):
        """【新增方法】初始化CSV文件，写入表头"""
        # 编码utf-8-sig 防止中文乱码
        with open(self.csv_file, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['关键词', '标题', '价格'])
            writer.writeheader()  # 写入表头

    def save_to_csv(self, data):
        """【新增方法】写入单条数据到CSV文件"""
        with open(self.csv_file, 'a', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['关键词', '标题', '价格'])
            writer.writerow(data)  # 写入商品数据

    def start_requests(self):
        if not self.token or not self.YOUR_COOKIE:
            self.logger.error("请设置环境变量 TAOBAO_TOKEN / TAOBAO_COOKIE")
            return
        for kw in self.kw_list:
            t = str(int(time.time() * 1000))

            n_params = {"device": "HMA-AL00", "isBeta": "false", "grayHair": "false", "from": "nt_history",
                        "brand": "HUAWEI", "info": "wifi", "index": "4", "rainbow": "", "schemaType": "auction",
                        "elderHome": "false", "isEnterSrpSearch": "true", "newSearch": "false", "network": "wifi",
                        "subtype": "", "hasPreposeFilter": "false", "prepositionVersion": "v2", "client_os": "Android",
                        "gpsEnabled": "false", "searchDoorFrom": "srp", "debug_rerankNewOpenCard": "false",
                        "homePageVersion": "v7", "searchElderHomeOpen": "false", "search_action": "initiative",
                        "sugg": "_4_1", "sversion": "13.6", "style": "list", "ttid": "600000@taobao_pc 10.7.0",
                        "needTabs": "true", "areaCode": "CN", "vm": "nw", "countryNum": "156", "m": "pc_sem", "page": 2,
                        "n": 48, "q": kw, "qSource": "url",
                        "pageSource": "tbpc.pc_sem_alimama/a.search_downSideRecommend.d3", "tab": "all",
                        "pageSize": "48", "totalPage": "100", "totalResults": "800000", "sourceS": "0",
                        "sort": "_coefp", "filterTag": "", "service": "", "prop": "", "loc": "", "start_price": None,
                        "end_price": None, "startPrice": None, "endPrice": None,
                        "p4pIds": "1002732693563,810094208202,524361998079,1014017497456,654505615533,826338370345,671503653424,996904779312,717230512579,943282430020,789894436619,1010874662810,880985674947,1004287250172,1025379749439,941947354163,898847312758,789800918992,929469933936,1013828216270,1027750637759,892914582671,1001934955271,937225195152,640275348713,979687007116,935102330968,881268353654,749452786169,1007204839590,861001880960,872037239120,983598560410,907331142451,970622254878,1013434218385,1018662675171,886613541583,927476107353,1024472310251,1008289247774,1018919921476,1014197555097,1027133408502,940117124994,1020493236177,983476674522,1029290879608",
                        "categoryp": "", "myCNA": "gdI3In72RVECAXjnZvEDKa6o",
                        "clk1": "804186e269f1a17732a9b8cdb5b92f7757b8",
                        "refpid": "mm_2898300158_3078300397_115665800437"}

            data = {"appId": "43356", "params": json.dumps(n_params, separators=(',', ':'))}
            n_data = json.dumps(data, separators=(',', ':'))
            sign_str = f"{self.token}&{t}&{self.appKey}&{n_data}"
            sign = hashlib.md5(sign_str.encode()).hexdigest()

            params = {'jsv': '2.7.2', 'appKey': self.appKey, 't': t, 'sign': sign,
                      'api': 'mtop.relationrecommend.wirelessrecommend.recommend', 'v': '2.0', 'type': 'jsonp',
                      'dataType': 'jsonp', 'callback': 'mtopjsonp3', 'data': n_data}
            req_url = f"https://h5api.m.taobao.com/h5/mtop.relationrecommend.wirelessrecommend.recommend/2.0/?{urllib.parse.urlencode(params)}"

            headers = {'referer': 'https://uland.taobao.com/',
                       'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Edg/146.0.0.0',
                       'cookie': self.YOUR_COOKIE}
            yield scrapy.Request(url=req_url, headers=headers, callback=self.parse, meta={'kw': kw}, dont_filter=True)

    def parse(self, response):
        kw = response.meta['kw']
        try:
            json_str = re.findall(r'mtopjsonp3\((.*)\)', response.text.strip())[0]
            json_data = json.loads(json_str)

            print(f"\n✅ {kw} 请求成功")
            items = json_data.get('data', {}).get('itemsArray', []) or json_data.get('data', {}).get('items', [])

            taobao_items = []
            for item in items:
                result = {
                    '关键词': kw,
                    '标题': item.get('title', '').replace('<span class=H>', '').replace('</span>', ''),
                    '价格': item.get('price')
                }
                print(result)
                # 调用新增方法，写入CSV
                self.save_to_csv(result)
                taobao_item = TaobaoItem()
                taobao_item['keyword'] = kw
                taobao_item['title'] = result['标题']
                taobao_item['price'] = result['价格']

                yield taobao_item


        except Exception as e:
            print(f"❌ {kw} 解析失败")