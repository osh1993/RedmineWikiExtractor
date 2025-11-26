from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from bs4 import BeautifulSoup
import time
import threading

class BrowserController:
    def __init__(self):
        self.driver = None

    def launch_browser(self, url):
        """Launches Chrome or Edge browser and navigates to the URL."""
        try:
            # Try Chrome first
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service)
        except Exception as e:
            print(f"Chrome failed: {e}. Trying Edge...")
            try:
                # Fallback to Edge
                service = EdgeService(EdgeChromiumDriverManager().install())
                self.driver = webdriver.Edge(service=service)
            except Exception as e2:
                raise Exception(f"Failed to launch browser: {e2}")

        self.driver.get(url)

    def get_page_content(self):
        """Returns the page source of the current page."""
        if not self.driver:
            raise Exception("Browser not initialized.")
        return self.driver.page_source

    def get_current_url(self):
        if not self.driver:
            return ""
        return self.driver.current_url

    def get_title(self):
        if not self.driver:
            return ""
        return self.driver.title

    def get_wiki_links(self, base_url):
        """
        Finds all links to other wiki pages in the main content area.
        Excludes system links (edit, history, etc.).
        """
        if not self.driver:
            raise Exception("Browser not initialized.")
        
        soup = BeautifulSoup(self.driver.page_source, 'html.parser')
        
        # Target main content only to avoid sidebar/menu links
        content_div = soup.find('div', {'class': 'wiki'})
        if not content_div:
            content_div = soup.find('div', {'id': 'content'})
        
        if not content_div:
            return []

        links = []
        # Redmine wiki links usually look like /projects/project_id/wiki/Page_Title
        for a in content_div.find_all('a', href=True):
            href = a['href']
            
            # Filter out system links
            if any(x in href for x in ['/edit', '/history', '/diff', '/annotate', '/rename', '/destroy']):
                continue
            
            # Filter out "new" page links
            if 'new' in a.get('class', []):
                continue

            if '/wiki/' in href:
                # Normalize to full URL
                if href.startswith('/'):
                    # Need domain from current url or base_url
                    if not base_url.endswith('/'):
                        domain = '/'.join(base_url.split('/')[:3]) # http://domain.com
                        full_url = domain + href
                    else:
                        full_url = base_url + href 
                elif href.startswith('http'):
                    full_url = href
                else:
                    continue 
                
                text = a.get_text(strip=True)
                links.append({'title': text, 'url': full_url})
        
        return links

    def close(self):
        if self.driver:
            self.driver.quit()
            self.driver = None
