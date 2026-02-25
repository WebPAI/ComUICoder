import os
import time
import shutil
from selenium import webdriver
import subprocess
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from config import GECKODRIVER_PATH, WEB_PROJECT_DIR
from playwright.sync_api import sync_playwright
import pathlib


def take_screenshot_for_app(html_path, screenshot_path):
    html_path = pathlib.Path(html_path).resolve()
    file_url = f"file://{html_path}"

    with sync_playwright() as p:
        browser = p.firefox.launch(headless=True)
        page = browser.new_page()
        page.goto(file_url)
        page.wait_for_selector("#app")
        app_element = page.locator("#app")
        app_element.screenshot(path=screenshot_path)
        browser.close()


def render_single_vue_file(vue_dir, html_file_path, screenshot_file, component_flag=False):
    src_dir = os.path.join(WEB_PROJECT_DIR, "src")
    if not os.path.exists(WEB_PROJECT_DIR):
        raise FileNotFoundError(f"Template project not found at {WEB_PROJECT_DIR}, try npm init + npm install")

    copied_items = []
    for item in os.listdir(vue_dir):
        if item.lower().endswith(".vue"):
            s = os.path.join(vue_dir, item)
            d = os.path.join(src_dir, item)
            shutil.copy2(s, d)
            copied_items.append(item)

    npm_cmd = "npm"
    if os.name == "nt" and not shutil.which("npm"):
        npm_cmd = r"D:\nodejs\npm.cmd"

    url = "http://localhost:5173"

    options = FirefoxOptions()
    options.add_argument("--headless")
    # options.binary_location = r"C:\Program Files\Mozilla Firefox\firefox.exe"
    driver = webdriver.Firefox(service=FirefoxService(GECKODRIVER_PATH), options=options)

    try:
        driver.get(url)
        time.sleep(5)
        ready_state = driver.execute_script("return document.readyState")
        error_html = driver.execute_script("""
                      const overlay = document.querySelector('vite-error-overlay');
                      if (!overlay) return null;
                      const shadow = overlay.shadowRoot;
                      return shadow ? shadow.innerHTML : null;
                    """)
        html_content = driver.page_source
        driver.get_full_page_screenshot_as_file(screenshot_file)
        print(f"Screenshot saved to {screenshot_file}")
        try:
            rendered_html = driver.execute_script("""
                let styles = '';
                for (let sheet of document.styleSheets) {
                    try {
                        for (let rule of sheet.cssRules) {
                            styles += rule.cssText + '\\n';
                        }
                    } catch(e) {
                    }
                }

                const appElement = document.getElementById('app');
                const renderedContent = appElement ? appElement.innerHTML : document.body.innerHTML;

                let html = '<!DOCTYPE html>\\n';
                html += '<html lang="en">\\n<head>\\n';
                html += '<meta charset="UTF-8">\\n';
                html += '<meta name="viewport" content="width=device-width, initial-scale=1.0">\\n';
                html += '<title>Generated Page</title>\\n';
                html += '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">\\n';
                html += '<style>\\n' + styles + '\\n</style>\\n';
                html += '</head>\\n<body>\\n';
                html += '<div id="app">' + renderedContent + '</div>\\n';
                html += '</body>\\n</html>';
                return html;
            """)
        except Exception as e:
            print(f"Warning: Failed to extract rendered HTML: {e}")
            rendered_html = driver.page_source
        if error_html:
            rendered_html += f"\n<!-- Vite Error Overlay -->\n<div id='__vite_error_overlay__'>{error_html}</div>\n"
        with open(html_file_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        if component_flag:
            take_screenshot_for_app(html_path=html_file_path, screenshot_path=screenshot_file)
        print(f"HTML saved to {html_file_path}")
    finally:
        driver.quit()
