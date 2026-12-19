# -*- coding: utf-8 -*-
"""宿の候補と写真を site/index.html の目印（<!--STAYS:X--> と <!--PHOTO:X-->）の間に書き込む。
使い方: python make_stays.py
宿・写真を直すときはこのファイルのデータだけ直して、もう一度流す（HTML を直接直さない）。
"""
import html
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "site", "index.html")

RQ = "?f_nen1=2027&f_tuki1=02&f_hi1=15&f_nen2=2027&f_tuki2=02&f_hi2=17&f_heya_su=1&f_otona_su=4"


def rakuten(no):
    return "https://hotel.travel.rakuten.co.jp/hotelinfo/plan/%s%s" % (no, RQ)


def rimg(no):
    return "https://trvimg.r10s.jp/share/HOTEL/%s/%s.jpg" % (no, no)


# 写真（Wikimedia Commons。作者とライセンスを必ず表示する）
PHOTOS = {}

# 宿（安い順）。price=1人1泊の表示、note=値段の出どころ
STAYS = {}

# ---------------------------------------------------------------- A 志賀高原
SQ = "plan/?&CheckIn_Year=2027&CheckIn_Month=2&CheckIn_Day=15&StayDate=&StayRooms=1&StayNinzu=4&StayNights=2&RateType="


def shiga(slug):
    return "https://resv.shigakogen.gr.jp/%s/%s" % (slug, SQ)


PHOTOS["A"] = [
    dict(src="https://upload.wikimedia.org/wikipedia/commons/thumb/0/0b/Shiga-kogen_Happo-Bunadaira-Ski-resort_Course.jpg/1280px-Shiga-kogen_Happo-Bunadaira-Ski-resort_Course.jpg",
         page="https://commons.wikimedia.org/wiki/File:Shiga-kogen_Happo-Bunadaira-Ski-resort_Course.jpg", who="MaedaAkihiko", lic="CC BY-SA 4.0",
         alt="志賀高原・発哺ブナ平のゲレンデ（2023年3月）"),
    dict(src="https://upload.wikimedia.org/wikipedia/commons/thumb/f/f8/Shiga-kogen_Ski-resort-gondola.jpg/1280px-Shiga-kogen_Ski-resort-gondola.jpg",
         page="https://commons.wikimedia.org/wiki/File:Shiga-kogen_Ski-resort-gondola.jpg", who="MaedaAkihiko", lic="CC BY-SA 4.0",
         alt="志賀高原のゴンドラと雪山（2023年3月）"),
]
STAYS["A"] = [
    dict(name="志賀グランドホテル", kind="ホテル・一の瀬", price="9,900円", per="素泊まり（朝食つき 11,400円／2食 13,000円）", pick=True,
         facts=["和室10〜14畳に4人（6人まで）", "温泉・露天風呂", "ゲレンデまで3分・バス停0分", "志賀のまん中"],
         text="2/15〜17・4人1室で空きと値段を確認できた中でいちばん安い。一の瀬は志賀の真ん中なので、ほかのスキー場へも動きやすい。",
         img=rimg(49370), links=[("予約（2/15・4名）", shiga("gurand-h")), ("公式", "https://shiga-grandhotel.com/")]),
    dict(name="志賀スイスイン", kind="温泉宿・発哺", price="10,000円〜", per="25歳以下の2食つき",
         facts=["和室12〜18畳（2〜4人）", "天然温泉・露天", "ゲレンデ0分", "バス停から送迎"],
         text="25歳以下だけの2食つきプランがある。ただ4人1室で日付を入れると出てこなかった（2人で見ると 2/15・16 は空き）。4人で取れるか予約画面か電話（0269-34-3456）で確認。",
         img="https://www.swiss-inn.jp/f-visual/photo01_w.jpg",
         links=[("予約（2/15・4名）", shiga("swiss-inn")), ("公式", "https://www.swiss-inn.jp/")]),
    dict(name="スポーツホテルシルバー志賀", kind="ホテル・一の瀬", price="10,100円", per="素泊まり（2食 14,500円）",
         facts=["和室6〜8畳に2〜4人", "温泉なし", "一の瀬ファミリーへ歩いて5分", "バス停が真横"],
         text="部屋にトイレ・洗面つき。温泉はないぶん素泊まりが安め。",
         img=None,  # 公式の写真は夏の森で宿が写っていないため外した
         links=[("予約（2/15・4名）", shiga("silvershiga")), ("公式", "https://www.silvershiga.com/")]),
    dict(name="志賀リバーサイドホテル", kind="ホテル・熊の湯", price="10,850円", per="2食つき（素泊まりなし）",
         facts=["和室トイレつき（2〜5人）", "温泉・露天・貸切風呂", "熊の湯スキー場へ歩いて30秒"],
         text="朝と夜のごはんがついてこの値段。食費を考えるといちばんお得。横手山へも歩いて10分ほど。",
         img=rimg(2444), links=[("予約（2/15・4名）", shiga("shiga-riverside-hotel")), ("公式", "http://www.avis.ne.jp/~srsh/")]),
    dict(name="癒しの宿 幸の湯", kind="ホテル・木戸池", price="11,000円", per="素泊まり（朝食 13,200円／2食 17,200円）",
         facts=["和室13畳（6人まで）", "温泉なし", "熊の湯・横手山へ無料送迎", "共有キッチンで自炊できる"],
         text="自炊して食費を浮かせたい人向け。",
         img=None, links=[("予約（2/15・4名）", shiga("sachinoyu")), ("公式", "https://www.sachinoyu.com")]),
    dict(name="ホテルサニー志賀", kind="ホテル・高天ヶ原", price="11,200円", per="素泊まり（訳あり2食 12,100円）",
         facts=["和室6〜18畳", "天然温泉（24時間）", "高天ヶ原ゲレンデの目の前", "スキー用品を借りられる"],
         text="「訳あり2食つき」が素泊まりと900円差。ゲレンデの目の前でレンタルもできる。",
         img=rimg(8405), links=[("予約（2/15・4名）", shiga("sunny-shiga")), ("公式", "http://www.sunny-shiga.com/")]),
]

# ---------------------------------------------------------------- B 野沢温泉
NQ = "plan/?stayYear=2027&stayMonth=2&stayDay=15&stayCount=2&roomCount=1&adultNum=4&dateUndecided=0"


def jalan(no):
    return "https://www.jalan.net/yad%s/%s" % (no, NQ)


PHOTOS["B"] = [
    dict(src="https://upload.wikimedia.org/wikipedia/commons/thumb/0/06/Nozawa_onsen_-_Flickr_-_GregTheBusker.jpg/1280px-Nozawa_onsen_-_Flickr_-_GregTheBusker.jpg",
         page="https://commons.wikimedia.org/wiki/File:Nozawa_onsen_-_Flickr_-_GregTheBusker.jpg", who="Greg Schechter", lic="CC BY 2.0",
         alt="雪の野沢温泉の温泉街（2015年2月）"),
    dict(src="https://upload.wikimedia.org/wikipedia/commons/thumb/1/1d/Nozawa_Onsen_01.jpg/1280px-Nozawa_Onsen_01.jpg",
         page="https://commons.wikimedia.org/wiki/File:Nozawa_Onsen_01.jpg", who="Hideyuki KAMON", lic="CC BY-SA 2.0",
         alt="野沢温泉スキー場のゲレンデと村（2007年1月）"),
]
STAYS["B"] = [
    dict(name="民宿モリ", kind="民宿", price="8,000円", per="素泊まり（朝食 9,500円／2食 12,000円）",
         facts=["和室6〜8畳", "外湯「十王堂の湯」まで歩いて1分", "ゲレンデまでは未確認"],
         text="2/15〜17・4人1室で空きがあった中でいちばん安い（じゃらん）。",
         img="https://cdn.jalan.jp/jalan/images/pict/Y7/Y339507/Y339507002.jpg",
         links=[("じゃらんで予約（2/15・4名）", jalan("339507")), ("観光協会のページ", "https://nozawakanko.jp/spot/spot-0-141/")]),
    dict(name="ヴィラカタシオ", kind="民宿", price="8,500円", per="素泊まり（朝食 10,000円／2食 12,500円）", pick=True,
         facts=["和室", "外湯「新田の湯」まで歩いて1分", "スキー場行きシャトルのバス停が目の前"],
         text="じゃらん・楽天の両方で空きと同じ値段を確認。空きはわずかなので、決めたら早めに。",
         img="https://cdn.jalan.jp/jalan/images/pict/Y4/Y371234/Y371234061.jpg",
         links=[("じゃらんで予約（2/15・4名）", jalan("371234")), ("楽天", "https://travel.rakuten.co.jp/HOTEL/16363/16363.html")]),
    dict(name="三十苅荘", kind="民宿", price="11,100円", per="素泊まり（朝食 12,100円／2食 14,500円）",
         facts=["10畳の和室", "外湯「麻釜の湯」まで歩いて1分", "じゃらんの口コミ 4.0（148件）"],
         text="口コミの評判がいい。ゲレンデまでの距離は未確認。",
         img="https://cdn.jalan.jp/jalan/images/pict/Y4/Y373894/Y373894117.jpg",
         links=[("じゃらんで予約（2/15・4名）", jalan("373894")), ("公式", "http://sanjarisan.com/")]),
    dict(name="モルゲンロート やまざき", kind="民宿", price="11,600円", per="素泊まり（朝食 12,800円／2食 14,400円）",
         facts=["和室10〜11畳（3〜5人）", "外湯「秋葉の湯」まで歩いて1分", "ゲレンデまで歩いて5分以内"],
         text="ゲレンデに歩いて行ける。",
         img="https://morgenrot-yamazaki.com/img/eyecatch.png",
         links=[("じゃらんで予約（2/15・4名）", jalan("343920")), ("公式", "https://morgenrot-yamazaki.com/")]),
]
STAY_NOTE_EXTRA = {
    "A": "既に見ていた「ホテルアストリア」「一望閣」は、2/15〜16 の2泊は公式のネット予約で空きなし（電話なら取れるかも）。",
    "B": "野沢は2月の平日でもほぼ満室。前に候補にしていた「源六」「ニューほしば」「梅之屋」は 2/15〜17 は空きなし。4軒とも宿に温泉はないが、村の無料の外湯（13か所）が歩いて1分。宿泊税 3.5% が別にかかる。",
}

# ---------------------------------------------------------------- C 湯沢
PHOTOS["C"] = [
    dict(src="https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Maiko_-_panoramio.jpg/1280px-Maiko_-_panoramio.jpg",
         page="https://commons.wikimedia.org/wiki/File:Maiko_-_panoramio.jpg", who="ebio", lic="CC BY-SA 3.0",
         alt="舞子スノーリゾートのゲレンデ（2009年2月）"),
    dict(src="https://upload.wikimedia.org/wikipedia/commons/9/94/Iwappara.jpg",
         page="https://commons.wikimedia.org/wiki/File:Iwappara.jpg", who="Famifamifami", lic="パブリックドメイン",
         alt="岩原スキー場（2004年2月）"),
]
STAYS["C"] = [
    dict(name="ゲストハウス扇和", kind="ゲストハウス・越後湯沢駅", price="4,000円〜", per="素泊まり",
         facts=["4人で1部屋（和室・最大5名）", "温泉（共用・17〜22時）", "駅から歩いて3分", "キッチンあり"],
         text="いちばん安い。布団は自分で敷く。冬は1か月前からキャンセル料100%なので、日にちを決めてから予約。値段は観光協会の掲載（2/15 の値段は未確認）。",
         img="https://storage.googleapis.com/production-os-assets/assets/22be71de-4aeb-4276-a663-00d91270755a",
         links=[("公式", "https://ghsenwa.com/"), ("予約", "https://beds24.com/booking2.php?propid=287331&lang=ja")]),
    dict(name="岩原 SAKAEYA", kind="ホテル・岩原スキー場", price="5,800円", per="素泊まり（平日）",
         facts=["和室6畳に4人", "天然温泉の展望風呂（24時間）", "駅から無料送迎", "朝食 7,700円／2食 11,500円"],
         text="岩原スキー場の中にある。公式の平日料金。2/15 の空きは電話かフォームで確認。",
         img=None, links=[("公式・料金", "https://www.iwapparasakaeya.com/facility/"), ("予約フォーム", "https://www.iwapparasakaeya.com/reservation/")]),
    dict(name="ロッヂ添路", kind="ロッジ・岩原", price="6,000円", per="素泊まり",
         facts=["和室", "大浴場", "リフト乗り場まで30m", "学生割引あり（公式）"],
         text="2/15〜17・4人で 48,000円（楽天）。駅から車で15分（送迎は未確認）。",
         img=rimg(67268), links=[("楽天で予約", rakuten(67268)), ("公式", "https://yuzawa.jp/soeji/n.html")]),
    dict(name="島村ロッヂ", kind="ロッジ・越後湯沢駅", price="6,500円", per="素泊まり（朝食つき 7,500円）",
         facts=["和室6〜10畳", "源泉かけ流しの温泉", "駅から歩いて10分"],
         text="2/15〜17・4人で 52,000円（楽天）。駅前の店でごはんを食べに出やすい。",
         img=rimg(140993), links=[("楽天で予約", rakuten(140993)), ("観光協会のページ", "https://www.e-yuzawa.gr.jp/stay/shimamura-lodge/")]),
    dict(name="ロッヂウィンターポイント", kind="ロッジ・舞子", price="7,500円", per="2食つき", pick=True,
         facts=["和室6畳に2〜4人", "朝ごはん・夜ごはんつき", "ゲレンデまで1分", "駅から無料送迎バス"],
         text="2食つきなのに素泊まりの宿とほぼ同じ値段。2/15〜17・4人で 60,000円（楽天）。12/19 の時点で「残り4部屋」。",
         img=rimg(67058), links=[("楽天で予約", rakuten(67058)), ("公式", "http://park1.wakwak.com/~wpt/")]),
    dict(name="ロッヂ ヤングメイト", kind="ロッジ・舞子", price="7,500円", per="素泊まり",
         facts=["和室（6名まで・トイレつき）に4人", "男女別のお風呂", "舞子のゲレンデまで歩いて0分", "駅から無料シャトル"],
         text="公式の 2026-27 料金（2/15・16 は B期間）。食事は出ない。",
         img="https://www.youngmate.jp/wordpress/wp-content/uploads/2022/07/ogp-win-1024x512.jpg",
         links=[("公式・料金", "https://www.youngmate.jp/lodge/winter-rate"), ("予約", "https://www.jhpds.net/youngmate/hi/hip9000/hiw9001Init.do?yadNo=329075")]),
]

# ---------------------------------------------------------------- D 白馬
PHOTOS["D"] = [
    dict(src="https://upload.wikimedia.org/wikipedia/commons/thumb/9/99/Hakuba_Happo-one_Winter_Resort.JPG/1280px-Hakuba_Happo-one_Winter_Resort.JPG",
         page="https://commons.wikimedia.org/wiki/File:Hakuba_Happo-one_Winter_Resort.JPG", who="Ski Mania", lic="パブリックドメイン",
         alt="白馬八方の雪の村と山なみ"),
    dict(src="https://upload.wikimedia.org/wikipedia/commons/thumb/9/9f/Hakuba_47_Winter_Sports_Park_%285509129230%29.jpg/1280px-Hakuba_47_Winter_Sports_Park_%285509129230%29.jpg",
         page="https://commons.wikimedia.org/wiki/File:Hakuba_47_Winter_Sports_Park_(5509129230).jpg", who="Travis Sanders", lic="CC BY 2.0",
         alt="白馬47の斜面とスノーボーダー"),
]
STAYS["D"] = [
    dict(name="ヴィラ八方", kind="ロッジ・八方", price="4,000円〜", per="素泊まり（1室2名）",
         facts=["和室は2名まで → 4人なら2部屋", "温泉なし（八方温泉の割引券あり）", "ログコテージ 4人で 28,000円も"],
         text="いちばん安いが、予約は電話（0261-72-3138）。公式サイトの更新が古いので、今も営業しているか電話で確かめる。コテージは冬は常連で埋まりがち。",
         img=None, links=[("白馬村のページ", "https://www.vill.hakuba.nagano.jp/stay/happo/779.html"), ("公式", "http://www.v-happo.jp/")]),
    dict(name="ゲストハウスジャパン白馬", kind="ゲストハウス", price="6,500円〜", per="冬は洋朝食つき（公式）",
         facts=["4人部屋あり", "八方まで車で5分", "スキー場・駅へシャトル"],
         text="値段は観光協会の掲載（6,500〜16,000円）。どの食事つきの値段か、2/15 の値段は予約画面で確認。",
         img="https://www.theguesthousejapan.com/assets/images/hakuba/share.png",
         links=[("公式", "https://www.theguesthousejapan.com/hakuba/"), ("予約", "https://beds24.com/booking2.php?ownerid=76080&referer=BookingLink&lang=en")]),
    dict(name="ペンション リスの小屋", kind="ペンション・五竜寄り", price="8,300円", per="素泊まり（2泊以上）",
         facts=["4人部屋（ロフトつき）", "温泉は割引で入れる", "神城駅から送迎"],
         text="2/15〜17・4人で 66,400円（楽天）。平日のスキー場への送迎は相談。",
         img=rimg(6218), links=[("楽天で予約", rakuten(6218))]),
    dict(name="パンシオン ベルネージュ", kind="ペンション・五竜", price="8,800円", per="素泊まり（朝食つき 11,000円／2食 13,750円）", pick=True,
         facts=["洋室4ベッド", "大浴場（男女別）", "五竜ゲレンデへ無料送迎（車2分）", "駅からも送迎"],
         text="車がない4人でも動ける。ユース券が使える五竜のすぐそば。2/15〜17 の楽天の値段。",
         img=rimg(2566), links=[("楽天で予約", rakuten(2566)), ("公式", "http://belleneige.net/")]),
    dict(name="Lodge 山麓館", kind="ロッジ・白馬47の入口", price="8,800円", per="素泊まり",
         facts=["和洋室", "貸切風呂2つ（24時間）", "白馬47のゲレンデまで車1分", "楽天の評価 4.83"],
         text="2/15〜17・4人で 70,400円（楽天）。送迎は未確認（歩きになるかも）。",
         img=rimg(7590), links=[("楽天で予約", rakuten(7590)), ("公式", "http://www.sanrokukan.com/")]),
    dict(name="旅館 深雪", kind="旅館・八方", price="10,500円", per="素泊まり",
         facts=["和室に1〜4名", "天然温泉100%", "八方のゲレンデまで歩いて3分"],
         text="2/15〜17・4人で 84,000円（楽天）。八方の村の中で、夜も出歩きやすい。",
         img=rimg(5990), links=[("楽天で予約", rakuten(5990)), ("公式", "https://happou-miyuki.com/")]),
]


# ---------------------------------------------------------------- E 北海道（札幌）
_MY = "MIKI Yoshihito"
PHOTOS["E"] = [
    dict(src="https://upload.wikimedia.org/wikipedia/commons/thumb/1/17/Sapporo_Teine_Ski_Resort._%2831250544382%29.jpg/1280px-Sapporo_Teine_Ski_Resort._%2831250544382%29.jpg",
         page="https://commons.wikimedia.org/wiki/File:Sapporo_Teine_Ski_Resort._(31250544382).jpg", who=_MY, lic="CC BY 2.0",
         alt="サッポロテイネ（札幌の街を見下ろす斜面）"),
    dict(src="https://upload.wikimedia.org/wikipedia/commons/thumb/a/a3/Sapporo_Kokusai_Ski_Resort_%2840944680222%29.jpg/1280px-Sapporo_Kokusai_Ski_Resort_%2840944680222%29.jpg",
         page="https://commons.wikimedia.org/wiki/File:Sapporo_Kokusai_Ski_Resort_(40944680222).jpg", who=_MY, lic="CC BY 2.0",
         alt="札幌国際スキー場（青空のゲレンデ）"),
]
JQ = "plan/?screenId=UWW3101&stayYear=2027&stayMonth=2&stayDay=15&stayCount=1&roomCount=1&adultNum=4"
STAYS["E"] = [
    dict(name="リブマックスホステルズ札幌すすきの", kind="ホステル・相部屋", price="2,932円", per="朝食つき（2/16 は 3,038円）",
         facts=["男性専用の相部屋（二段ベッド）", "4人だけの部屋になるかは未確認", "すすきの駅から歩いて7分"],
         text="とにかく最安。ただ口コミでは「8ベッドの部屋」とあり、知らない人と同じ部屋になるかも。じゃらんの 2/15・4名の値段。",
         img=rimg(197638), links=[("じゃらん", "https://www.jalan.net/yad344214/"), ("楽天", "https://travel.rakuten.co.jp/HOTEL/197638/197638.html"), ("公式", "https://www.hotel-livemax.com/hokkaido/hostels_susukino/")]),
    dict(name="GRAND HOSTEL LDK 大通公園", kind="ゲストハウスの個室", price="5,150円", per="素泊まり（2/15・16 とも）", pick=True,
         facts=["和室に4人で1部屋", "部屋にシャワー・トイレ", "24時間のラウンジ・台所", "スキーバス乗り場まで歩いて6〜8分"],
         text="4人だけの部屋で、2泊とも同じ値段・空きあり（じゃらん「3名以上グループ割」）。旧 THE STAY SAPPORO ANNEX。",
         img="https://gh-ldk.jp/odoripark/og-img.jpg",
         links=[("じゃらんで予約（2/15・4名）", "https://www.jalan.net/yad371498/" + JQ), ("楽天", "https://travel.rakuten.co.jp/HOTEL/192202/192202.html"), ("公式", "https://gh-ldk.jp/odoripark/")]),
    dict(name="GRAND HOSTEL LDK 札幌", kind="ゲストハウスの個室", price="5,200円", per="素泊まり（早割30）",
         facts=["4人部屋の個室", "シャワー・トイレは共用", "台所・無料の飲み物", "すすきの駅から歩いて8分"],
         text="旧 THE STAY SAPPORO（2025年4月に改名）。早割は30日前まで。12/19 の時点で 2/15 は「残り1部屋」。",
         img="https://gh-ldk.jp/sapporo/og-img.jpg",
         links=[("じゃらん", "https://www.jalan.net/yad346216/"), ("楽天", "https://travel.rakuten.co.jp/HOTEL/148889/148889.html"), ("公式", "https://gh-ldk.jp/sapporo/")]),
    dict(name="Guest House NONAKA", kind="和室の民宿", price="5,500円", per="素泊まり（楽天・2名1室）",
         facts=["和室2〜3名 → 4人なら2部屋", "風呂・トイレは共用", "すすきのから歩いて10分"],
         text="楽天は両日とも「残り1部屋」。2部屋目は公式の予約フォームか電話で（予約は2か月前から）。タオル・歯ブラシは持参。",
         img="https://ryokan-nonaka.com/wp-content/themes/nonaka-x-t9/assets/images/exterior.jpg",
         links=[("予約フォーム", "https://ryokan-nonaka.com/reserve/"), ("楽天", "https://hotel.travel.rakuten.co.jp/hotelinfo/plan/15448"), ("公式", "https://ryokan-nonaka.com/")]),
    dict(name="天然温泉プレミアホテル-CABIN-札幌", kind="ビジネスホテル", price="5,694円〜", per="素泊まり（禁煙の和モダン 6,117円）",
         facts=["4人で1部屋（ベッド3＋布団1）", "天然温泉の大浴場・露天・サウナ", "スキーバス乗り場まで歩いて4〜5分"],
         text="すべった後に温泉に入りたいならここ。安いプランは「じゃらんのお得な10日間」で 12/31 までの予約が条件。通常は 6,250円〜。",
         img="https://cabin.kenhotels.com/sapporo/assets/images/meta/ogimage.jpg",
         links=[("じゃらん", "https://www.jalan.net/yad313982/"), ("公式", "https://cabin.kenhotels.com/sapporo/")]),
    dict(name="ALPHABED INN 札幌大通公園", kind="アパートメント（キッチンつき）", price="7,080円", per="素泊まり",
         facts=["40㎡以上・最大6名", "ダブル1＋ロフトベッド2（2人はダブルを共有）", "ミニキッチン・バスとトイレ別", "大通駅から歩いて5分"],
         text="広くて自炊もできる。じゃらんの「リニューアル記念50%OFF」の値段。",
         img=rimg(181195), links=[("じゃらん", "https://www.jalan.net/yad367104/"), ("楽天", "https://travel.rakuten.co.jp/HOTEL/181195/181195.html"), ("公式", "https://alphabed-inn.jp/sapporo")]),
]


STAY_NOTE = {"E": "札幌は宿泊税が1人1泊300円かかる（宿で払う。下の値段には入っていない）。"}
STAY_NOTE.update(STAY_NOTE_EXTRA)


def esc(s):
    return html.escape(s, quote=True)


def render_photos(key):
    ps = PHOTOS.get(key) or []
    if not ps:
        return ""
    imgs = "".join('<img src="%s" alt="%s" loading="lazy" referrerpolicy="no-referrer">' % (esc(p["src"]), esc(p["alt"])) for p in ps)
    cred = "／".join('<a href="%s" target="_blank" rel="noopener">%s</a>（%s・%s）' % (esc(p["page"]), esc(p["alt"]), esc(p["who"]), esc(p["lic"])) for p in ps)
    cls = "pair" if len(ps) > 1 else ""
    return ('<figure class="photo"><div class="%s">%s</div><figcaption>写真：Wikimedia Commons より %s</figcaption></figure>'
            % (cls, imgs, cred))


def render_stays(key):
    out = ['<h3>宿をえらぶ（安い順・1人1泊）</h3>',
           '<p class="note">写真は各宿のページの写真です（押すと宿のページへ）。値段は 2/15〜17・大人4人で調べた 12/19 時点の目安。番号で「%s-2がいい」のように伝えてください。</p>' % key,
           ('<p class="note">%s</p>' % esc(STAY_NOTE[key])) if key in STAY_NOTE else '',
           '<ol class="stays">']
    for i, s in enumerate(STAYS[key], 1):
        code = "%s-%d" % (key, i)
        first = s["links"][0][1]
        if s.get("img"):
            pic = ('<a class="pic" href="%s" target="_blank" rel="noopener"><img src="%s" alt="%sの写真" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">写真は宿のページで</a>'
                   % (esc(first), esc(s["img"]), esc(s["name"])))
        else:
            pic = '<a class="pic" href="%s" target="_blank" rel="noopener">写真は宿のページで</a>' % esc(first)
        facts = "".join("<li>%s</li>" % esc(f) for f in s["facts"])
        links = "".join('<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(u), esc(t)) for t, u in s["links"])
        out.append(
            '<li class="stay%s" id="%s">%s<div><h4><span class="code">%s</span>%s <span class="kind">%s</span></h4>'
            '<div class="yen">%s<small>%s</small></div><ul class="facts">%s</ul><p>%s</p><div class="go">%s</div></div></li>'
            % (" pick" if s.get("pick") else "", code.lower(), pic, code, esc(s["name"]), esc(s["kind"]),
               esc(s["price"]), esc(s["per"]), facts, esc(s["text"]), links))
    out.append("</ol>")
    return "\n".join(out)


def put(page, tag, key, body):
    pat = re.compile(r"<!--%s:%s-->.*?<!--/%s:%s-->" % (tag, key, tag, key), re.S)
    if not pat.search(page):
        raise SystemExit("目印が見つからない: %s:%s" % (tag, key))
    return pat.sub(lambda m: "<!--%s:%s-->\n%s\n<!--/%s:%s-->" % (tag, key, body, tag, key), page)


def main():
    page = io.open(PAGE, encoding="utf-8").read()
    for key in STAYS:
        page = put(page, "STAYS", key, render_stays(key))
    for key in PHOTOS:
        page = put(page, "PHOTO", key, render_photos(key))
    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(page)
    print("宿:", {k: len(v) for k, v in STAYS.items()}, "写真:", {k: len(v) for k, v in PHOTOS.items()})


if __name__ == "__main__":
    main()
