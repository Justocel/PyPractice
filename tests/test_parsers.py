from market_scraper.scrapers.static_scraper import parse_books_html


def test_parse_books_html_extracts_products() -> None:
    html = """
    <html><body>
      <article class="product_pod">
        <p class="star-rating Three"></p>
        <h3><a title="My Book" href="my-book/index.html">My Book</a></h3>
        <p class="price_color">£51.77</p>
        <p class="instock availability">In stock</p>
      </article>
      <article class="product_pod">
        <p class="star-rating Five"></p>
        <h3><a title="Second Book" href="second-book/index.html">Second Book</a></h3>
        <p class="price_color">£30.00</p>
        <p class="instock availability">Out of stock</p>
      </article>
    </body></html>
    """
    rows = parse_books_html(html, base_url="https://books.toscrape.com/catalogue/")
    assert len(rows) == 2
    assert rows[0].product_name == "My Book"
    assert rows[0].price == 51.77
    assert rows[0].rating == 3.0
    assert rows[0].in_stock is True
    assert rows[1].in_stock is False

