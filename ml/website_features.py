
from url_features import extract_url_features
from html_features import extract_html_features


def extract_website_features(url, html):

    url_features = extract_url_features(url)

    html_features = extract_html_features(
        html, url
    )

    features = {
        **url_features,
        **html_features
    }

    if len(features) != 26:
        raise ValueError(
            "Expected exactly 26 features"
        )

    return features


if __name__ == "__main__":

    url = "https://example.com"

    html = """
    <html>
        <head>
            <title>Example Website</title>
            <meta name="description"
                  content="Example page">
            <link rel="stylesheet"
                  href="style.css">
        </head>
        <body>
            <h1>Welcome</h1>
            <img src="logo.png">
            <script src="app.js"></script>
            <footer>Copyright 2026</footer>
        </body>
    </html>
    """

    features = extract_website_features(
        url, html
    )

    print("\nWEBSITE FEATURES\n")

    for name, value in features.items():
        print(f"{name}: {value}")

    print("\nTotal features:", len(features))