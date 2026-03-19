# Example Scraping Scenarios

Use the following parameters in the `app.py` Streamlit interface to test the system.

## Scenario 1: Basic E-commerce (Static)
This site doesn't require JS, so it's excellent for testing the fast, CPU-friendly mode.

- **URL**: `http://books.toscrape.com/catalogue/category/books/science_22/index.html`
- **Instructions**: `extract book title, price, and cover image link`
- **Output format**: `CSV`
- **Pages**: `2`
- **Dynamic Website**: *Unchecked*
- **Visible Browser**: *Unchecked*

*Expected outcome:* The system will swiftly request the HTML, find the repeating `<article class="product_pod">` containers, extract the titles, prices, hit the next page, and return 40 records in CSV format.

## Scenario 2: Dynamic Website & JavaScript Loading
A hypothetical site (`quotes.toscrape.com/scroll`) or another Single Page Application.

- **URL**: `https://quotes.toscrape.com/js/`
- **Instructions**: `quote text, author name, tags`
- **Output format**: `JSON`
- **Pages**: `1`
- **Dynamic Website**: *Checked*
- **Visible Browser**: *Unchecked*

*Expected outcome:* Playwright boots up in the background, waits for the JS `div` objects to populate, and successfully builds the dataset.

## Scenario 3: Testing Pattern Memory (Reuse)
Pattern memory speeds up consecutive runs on visually identical sites.

**Run 1:**
- **URL**: `http://books.toscrape.com/catalogue/category/books/travel_2/index.html`
- **Instructions**: `title, price, availability`
- **Pages**: `1`
- **Dynamic**: *Unchecked*

**Run 2:**
- **URL**: `http://books.toscrape.com/catalogue/category/books/mystery_3/index.html` (Same underlying HTML skeleton, different content).
- **Instructions**: `title, price`
- **Pages**: `1`
- **Dynamic**: *Unchecked*

*Expected outcome:* On the second run, the Streamlit UI should output: `Detected similarity to books.toscrape.com. Reusing learned pattern.`

## Scenario 4: CAPTCHA Simulation
Since hitting a real CAPTCHA deliberately is difficult, you can simulate it by pointing the scraper at a heavily protected site like a local mock server or a known stringent login page, and checking the "Visible Browser" flag.

- **URL**: Any cloudflare-protected waiting room.
- **Dynamic Website**: *Checked*
- **Visible Browser**: *Checked*

*Expected outcome:* The system pauses, Streamlit shows an alert that a CAPTCHA was detected, and waits 60 seconds. You manually solve it in the visible Chromium window. The scraper resumes and finishes parsing.
