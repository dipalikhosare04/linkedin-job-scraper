from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import csv

KEYWORDS = [
    "software intern",
    "data science intern",
    "machine learning intern",
    "artificial intelligence intern",
    "python intern",
    "cybersecurity intern"
]

BASE_URL = "https://www.linkedin.com/jobs/search/?keywords={}&location=India"
MAX_JOBS_PER_KEYWORD = 40   # 🔥 time optimization


def scrape_keyword(page, keyword):
    print(f"\nScraping: {keyword}")
    page.goto(BASE_URL.format(keyword.replace(" ", "%20")), timeout=60000)
    page.wait_for_selector("div.base-search-card")

    # limited scroll (FAST)
    for _ in range(3):
        page.mouse.wheel(0, 2000)
        page.wait_for_timeout(1500)

    soup = BeautifulSoup(page.content(), "html.parser")
    jobs = soup.select("div.base-search-card")[:MAX_JOBS_PER_KEYWORD]

    data = []

    for job in jobs:
        title = job.select_one("h3.base-search-card__title")
        company = job.select_one("h4.base-search-card__subtitle a")
        location = job.select_one("span.job-search-card__location")
        date = job.select_one("time")
        link = job.select_one("a.base-card__full-link")

        data.append([
            title.text.strip() if title else "N/A",
            company.text.strip() if company else "N/A",
            location.text.strip() if location else "N/A",
            date.text.strip() if date else "N/A",
            link["href"] if link else "N/A",
            keyword
        ])

    print(f"Collected {len(data)} jobs")
    return data


def remove_duplicates(data):
    seen = set()
    final = []
    for row in data:
        if row[4] not in seen:
            seen.add(row[4])
            final.append(row)
    return final


def main():
    all_jobs = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for keyword in KEYWORDS:
            all_jobs.extend(scrape_keyword(page, keyword))

        browser.close()

    final_data = remove_duplicates(all_jobs)

    with open("linkedin_internships.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "job_title",
            "company_name",
            "location",
            "posted_date",
            "job_url",
            "keyword"
        ])
        writer.writerows(final_data)

    print(f"\n✅ Final records: {len(final_data)}")
    print("✅ Saved as linkedin_internships.csv")


if __name__ == "__main__":
    main()
