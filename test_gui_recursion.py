import unittest
from unittest.mock import MagicMock, patch
import tkinter as tk
from wiki_extractor_gui import WikiExtractorGUI
from browser_controller import BrowserController

class TestWikiExtractorGUI(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        # Mock after to execute immediately
        self.root.after = lambda delay, callback, *args: callback(*args)
        self.app = WikiExtractorGUI(self.root)
        self.app.browser = MagicMock()
        # Suppress mainloop for testing
        self.root.update = MagicMock()

    def tearDown(self):
        self.root.destroy()

    def test_save_page_filtering(self):
        # Mock content with unwanted elements
        html_content = """
        <html>
            <body>
                <div class="wiki">
                    <h1>Title</h1>
                    <p>Content</p>
                    <div class="contextual">Menu</div>
                    <p class="other-formats">Export</p>
                </div>
            </body>
        </html>
        """
        
        # Mock file writing
        with patch('builtins.open', unittest.mock.mock_open()) as mock_file:
            self.app.save_page("Test Page", html_content, "http://url")
            
            # Check if content was filtered
            handle = mock_file()
            written_content = handle.write.call_args[0][0]
            
            self.assertIn("# Test Page", written_content)
            self.assertIn("Content", written_content)
            self.assertNotIn("Menu", written_content)
            self.assertNotIn("Export", written_content)

    def test_recursive_download(self):
        # Setup mocks
        self.app.url_entry.insert(0, "http://base")
        self.app.browser.get_current_url.return_value = "http://base/wiki/Start"
        
        # Mock get_wiki_links to simulate a small graph
        # Start -> Page1
        # Page1 -> Page2
        # Page2 -> Start (cycle)
        def mock_get_links(base_url):
            current_url = self.app.browser.driver.get.call_args[0][0] if self.app.browser.driver.get.called else "http://base/wiki/Start"
            if "Start" in current_url:
                return [{'title': 'Page1', 'url': 'http://base/wiki/Page1'}]
            elif "Page1" in current_url:
                return [{'title': 'Page2', 'url': 'http://base/wiki/Page2'}]
            elif "Page2" in current_url:
                return [{'title': 'Start', 'url': 'http://base/wiki/Start'}]
            return []

        self.app.browser.get_wiki_links.side_effect = mock_get_links
        self.app.browser.get_page_content.return_value = "<html><div class='wiki'>Content</div></html>"
        self.app.browser.get_title.return_value = "Title"

        # Run recursive download
        with patch('builtins.open', unittest.mock.mock_open()):
             # Mock threading to run synchronously
            with patch('threading.Thread') as mock_thread:
                self.app.download_linked()
                target = mock_thread.call_args[1]['target']
                target()

        # Verify navigation
        # Should visit Page1, Page2. Start is already visited.
        # driver.get should be called for Page1 and Page2
        calls = [c[0][0] for c in self.app.browser.driver.get.call_args_list]
        self.assertIn('http://base/wiki/Page1', calls)
        self.assertIn('http://base/wiki/Page2', calls)
        self.assertEqual(len(set(calls)), 2) # Should handle cycle and not visit Start again via get()

if __name__ == '__main__':
    unittest.main()
