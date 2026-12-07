
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlsplit

import tldextract

extractor = tldextract.TLDExtract(
    suffix_list_urls=(),
    include_psl_private_domains=True
)


def get_domain(url):
    hostname = urlsplit(url).hostname or ""
    result = extractor(hostname)

    if result.suffix:
        return f"{result.domain}.{result.suffix}".lower()

    return hostname.lower()


def extract_html_features(html, url):

    if not html or not html.strip():
        raise ValueError("Empty HTML content")

    soup = BeautifulSoup(html, "html.parser")

    page_domain = get_domain(url)

    if not page_domain:
        raise ValueError("Invalid page domain")

    text = soup.get_text(" ", strip=True).lower()

    # 1. Website title

    title = soup.find("title")

    has_title = int(
        title is not None
        and bool(title.get_text(strip=True))
    )

    # 2. Favicon

    has_favicon = int(any(
        "icon" in link.get("rel", [])
        or "shortcut" in link.get("rel", [])
        for link in soup.find_all("link")
    ))

    # 3. Description

    has_description = int(any(
        str(meta.get("name", "")).lower()
        == "description"
        and bool(meta.get("content", "").strip())
        for meta in soup.find_all("meta")
    ))

    # 4. Password field

    has_password = int(any(
        str(tag.get("type", "")).lower()
        == "password"
        for tag in soup.find_all("input")
    ))

    # 5. Hidden fields

    has_hidden = int(any(
        str(tag.get("type", "")).lower()
        == "hidden"
        for tag in soup.find_all("input")
    ))

    # 6. Submit button

    has_submit = int(
        any(
            str(tag.get("type", "")).lower()
            == "submit"
            for tag in soup.find_all("input")
        )
        or any(
            str(tag.get("type", "submit")).lower()
            == "submit"
            for tag in soup.find_all("button")
            if tag.find_parent("form")
        )
    )

    # 7. External form submission

    has_external_form = 0

    for form in soup.find_all("form"):

        action = form.get("action", "").strip()

        if not action:
            continue

        target_url = urljoin(url, action)

        if urlsplit(target_url).scheme not in (
            "http", "https"
        ):
            continue

        target_domain = get_domain(target_url)

        if target_domain and target_domain != page_domain:
            has_external_form = 1
            break

    # 8. Social network links

    social_domains = {
        "facebook.com",
        "instagram.com",
        "twitter.com",
        "x.com",
        "linkedin.com",
        "youtube.com",
        "tiktok.com",
        "pinterest.com"
    }

    has_social = int(any(
        get_domain(urljoin(url, link["href"]))
        in social_domains
        for link in soup.find_all("a", href=True)
    ))

    # 9. Copyright information

    has_copyright = int(
        "copyright" in text or "©" in text
    )

    # 10-13. HTML element counts

    features = {
        "HasTitle": has_title,
        "HasFavicon": has_favicon,
        "HasDescription": has_description,
        "HasPasswordField": has_password,
        "HasHiddenFields": has_hidden,
        "HasSubmitButton": has_submit,
        "HasExternalFormSubmit": has_external_form,
        "HasSocialNet": has_social,
        "HasCopyrightInfo": has_copyright,
        "NoOfiFrame": len(soup.find_all("iframe")),
        "NoOfImage": len(soup.find_all("img")),
        "NoOfJS": len(soup.find_all("script")),
        "NoOfCSS": sum(
            "stylesheet" in tag.get("rel", [])
            for tag in soup.find_all("link")
        )
    }

    return features


# Test using sample HTML

if __name__ == "__main__":

    sample_html = """
    <html>
        <head>
            <title>Test Website</title>
            <meta name="description" content="Test page">
            <link rel="icon" href="favicon.ico">
            <link rel="stylesheet" href="style.css">
        </head>

        <body>
            <form action="/login">
                <input type="password">
                <input type="hidden">
                <button type="submit">Login</button>
            </form>

            <img src="logo.png">

            <script src="app.js"></script>

            <footer>Copyright 2026</footer>
        </body>
    </html>
    """

    features = extract_html_features(
        sample_html,
        "https://example.com"
    )

    print("HTML FEATURES\n")

    for name, value in features.items():
        print(f"{name}: {value}")

    print("\nTotal HTML features:", len(features))