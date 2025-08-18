from http.server import HTTPServer, SimpleHTTPRequestHandler
from jinja2 import Environment, FileSystemLoader, select_autoescape
from dotenv import load_dotenv
import os
import datetime
import pandas
import collections


def generate_prefix(age):
    age_lastn = age % 10
    age_prelastn = age // 10 % 10
    if age_lastn == 1:
        if age_prelastn == 1:
            prefix = "лет"
        else:
            prefix = "год"
    elif age_lastn in {2, 3, 4}:
        if age_prelastn == 1:
            prefix = "лет"
        else:
            prefix = "годa"
    else:
        prefix = "лет"
    return prefix


def main():
    load_dotenv()
    env = Environment(
        loader=FileSystemLoader("."),
        autoescape=select_autoescape(["html", "xml"])
    )
    table_name = os.environ["TABLE_FILENAME"]
    excel_data_df = pandas.read_excel(
        io=table_name,
        na_values=" ",
        keep_default_na=False
    )
    unsorted_wines = excel_data_df.to_dict("records")
    drinks = collections.defaultdict(list)
    template = env.get_template("template.html")
    foundation_year = 1920
    now = datetime.date.today()
    age = now.year - foundation_year
    for wine in unsorted_wines:
        category = wine["Категория"]
        del wine["Категория"]
        drinks[category].append(wine)
    rendered_page = template.render(
        company_age='{} {}'.format(age, generate_prefix(age)),
        categories=drinks
    )
    with open("index.html", "w", encoding="utf8") as file:
        file.write(rendered_page)

    server = HTTPServer(("0.0.0.0", 8000), SimpleHTTPRequestHandler)
    server.serve_forever()


if __name__ == "__main__":
    main()
