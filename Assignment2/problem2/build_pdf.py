### puts the diagram inside the html and prints it to pdf
import pathlib
from playwright.sync_api import sync_playwright
html=pathlib.Path('problem2.html').read_text(encoding='utf-8')
svg=pathlib.Path('architecture.svg').read_text(encoding='utf-8')
html=html.replace('{{DIAGRAM}}',svg)
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page()
    pg.set_content(html)
    pg.pdf(path='../c0966684_problem2.pdf',format='Letter',print_background=True,prefer_css_page_size=True)
    b.close()
print("pdf written")
