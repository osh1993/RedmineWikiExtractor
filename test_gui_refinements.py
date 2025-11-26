import unittest
from unittest.mock import MagicMock, patch
import tkinter as tk
from wiki_extractor_gui import WikiExtractorGUI
import wiki_extractor

class TestWikiExtractorGUI(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        # Mock after to execute immediately
        self.root.after = lambda delay, callback, *args: callback(*args)
        self.app = WikiExtractorGUI(self.root)
        # Suppress mainloop for testing
        self.root.update = MagicMock()

    def tearDown(self):
        self.root.destroy()

    @patch('wiki_extractor.connect_redmine')
    @patch('wiki_extractor.get_projects')
    def test_url_sanitization(self, mock_get_projects, mock_connect):
        # Setup mocks
        mock_redmine = MagicMock()
        mock_connect.return_value = mock_redmine
        mock_get_projects.return_value = []

        # Simulate User Input with path
        self.app.url_entry.insert(0, "http://www.hrdx.kr:8000/projects/comparty")
        self.app.user_entry.insert(0, "user")
        self.app.pass_entry.insert(0, "pass")

        # Trigger Connection
        # Mock threading to run immediately in main thread
        with patch('threading.Thread') as mock_thread:
            self.app.start_connection()
            # Manually run target
            target = mock_thread.call_args[1]['target']
            args = mock_thread.call_args[1]['args']
            target(*args)

        # Verify URL was sanitized in call
        mock_connect.assert_called_with("http://www.hrdx.kr:8000", "", "user", "pass", {'verify': True})
        
        # Verify Entry widget was updated
        self.assertEqual(self.app.url_entry.get(), "http://www.hrdx.kr:8000")

    @patch('wiki_extractor.get_wiki_pages')
    def test_manual_project_entry(self, mock_get_pages):
        # Setup state
        self.app.redmine = MagicMock()
        mock_get_pages.return_value = []

        # Simulate Manual Entry
        self.app.project_combo.set("comparty")
        
        # Trigger Selection logic directly (simulating Return key or selection)
        with patch('threading.Thread') as mock_thread:
            self.app.on_project_select(None)
            # Manually run target
            target = mock_thread.call_args[1]['target']
            args = mock_thread.call_args[1]['args']
            target(*args)

        # Verify logic called with manual ID
        mock_get_pages.assert_called_with(self.app.redmine, "comparty")

if __name__ == '__main__':
    unittest.main()
