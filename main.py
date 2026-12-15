import flet as ft
import requests

AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{}.json"


def weather_info(code):
    """JMA weather code -> (emoji, text), based on the first digit."""
    c = str(code)
    table = {
        "1": ("☀️", "晴れ"),
        "2": ("☁️", "くもり"),
        "3": ("🌧️", "雨"),
        "4": ("❄️", "雪"),
    }
    emoji, text = table.get(c[:1], ("❓", "不明"))
    specials = {
        "101": "晴れ時々くもり", "102": "晴れ一時雨", "110": "晴れのち時々くもり",
        "111": "晴れのちくもり", "112": "晴れのち一時雨", "113": "晴れのち雨",
        "201": "くもり時々晴れ", "202": "くもり一時雨", "203": "くもり時々雨",
        "210": "くもりのち晴れ", "212": "くもりのち雨", "301": "雨時々晴れ",
        "302": "雨時々くもり", "311": "雨のち晴れ", "313": "雨のちくもり",
    }
    return emoji, specials.get(c, text)


def main(page: ft.Page):
    page.title = "天気予報"
    page.appbar = ft.AppBar(title=ft.Text("天気予報"), bgcolor=ft.Colors.INDIGO, color=ft.Colors.WHITE)

    area = requests.get(AREA_URL).json()

    title_text = ft.Text("左のリストから地域を選択してください", size=20)
    forecast_view = ft.ResponsiveRow()

    def show_forecast(code, name):
        title_text.value = f"{name} ({code})"
        forecast_view.controls.clear()
        try:
            data = requests.get(FORECAST_URL.format(code)).json()
            weekly = data[1]["timeSeries"]
            dates = weekly[0]["timeDefines"]
            codes = weekly[0]["areas"][0]["weatherCodes"]
            t_min = weekly[1]["areas"][0]["tempsMin"]
            t_max = weekly[1]["areas"][0]["tempsMax"]

            for d, c, lo, hi in zip(dates, codes, t_min, t_max):
                emoji, text = weather_info(c)
                lo_text = f"{lo}°C" if lo else "-"
                hi_text = f"{hi}°C" if hi else "-"
                forecast_view.controls.append(
                    ft.Container(
                        col={"xs": 6, "md": 4, "xl": 3},
                        padding=15,
                        bgcolor=ft.Colors.WHITE,
                        border_radius=10,
                        content=ft.Column(
                            [
                                ft.Text(d[:10], weight=ft.FontWeight.BOLD),
                                ft.Text(emoji, size=40),
                                ft.Text(text),
                                ft.Row(
                                    [
                                        ft.Text(lo_text, color=ft.Colors.BLUE),
                                        ft.Text("/"),
                                        ft.Text(hi_text, color=ft.Colors.RED),
                                    ],
                                    alignment=ft.MainAxisAlignment.CENTER,
                                ),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                    )
                )
        except Exception as ex:
            forecast_view.controls.append(ft.Text(f"取得に失敗しました: {ex}"))
        page.update()

    # Sidebar: centers (ExpansionTile) -> offices (ListTile)
    sidebar = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
    for center in area["centers"].values():
        tiles = []
        for code in center["children"]:
            name = area["offices"][code]["name"]
            tiles.append(
                ft.ListTile(
                    title=ft.Text(name),
                    subtitle=ft.Text(code),
                    on_click=lambda e, code=code, name=name: show_forecast(code, name),
                )
            )
        sidebar.controls.append(
            ft.ExpansionTile(title=ft.Text(center["name"]), controls=tiles)
        )

    page.add(
        ft.SafeArea(
            expand=True,
            content=ft.Row(
                [
                    ft.Container(sidebar, width=260, bgcolor=ft.Colors.BLUE_GREY_100),
                    ft.Container(
                        ft.Column(
                            [title_text, forecast_view],
                            scroll=ft.ScrollMode.AUTO,
                            expand=True,
                        ),
                        expand=True,
                        padding=20,
                    ),
                ],
                expand=True,
            ),
        )
    )


if __name__ == "__main__":
    ft.run(main)