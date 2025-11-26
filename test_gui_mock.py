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
    def test_connect_and_list_projects(self, mock_get_projects, mock_connect):
        # Setup mocks
        mock_redmine = MagicMock()
        mock_connect.return_value = mock_redmine
        
        mock_project = MagicMock()
        mock_project.name = "Test Project"
        mock_project.identifier = "test-project"
        mock_get_projects.return_value = [mock_project]

        # Simulate User Input
        self.app.url_entry.insert(0, "http://fake.url")
        self.app.user_entry.insert(0, "user")
        self.app.pass_entry.insert(0, "pass")
        self.app.verify_ssl_var.set(False)

        # Trigger Connection (Directly call the threaded function to avoid threading issues in test)
        self.app.connect_and_list_projects("http://fake.url", None, "user", "pass", False)

        # Verify calls
        mock_connect.assert_called_with("http://fake.url", None, "user", "pass", {'verify': False})
        mock_get_projects.assert_called_with(mock_redmine)
        
        # Verify UI update (need to process pending events or check internal state)
        # Since we mocked root.after in the real app (or rather, we rely on it), 
        # we might need to simulate the lambda calls. 
        # But for simplicity, let's check if self.projects was updated.
        self.assertEqual(len(self.app.projects), 1)
        self.assertEqual(self.app.projects[0].identifier, "test-project")

    @patch('wiki_extractor.get_wiki_pages')
    def test_fetch_pages(self, mock_get_pages):
        # Setup state
        self.app.redmine = MagicMock()
        
        mock_page = MagicMock()
        mock_page.title = "Home"
        mock_get_pages.return_value = [mock_page]

        # Simulate Project Selection
        self.app.project_combo['values'] = ["Test Project (test-project)"]
        self.app.project_combo.current(0)
        
        # Trigger Selection logic directly
        # We need to mock the thread start or call the target directly
        with patch('threading.Thread') as mock_thread:
            self.app.on_project_select(None)
            # Check if thread was started targeting fetch_pages_thread
            args = mock_thread.call_args[1]['args']
            target = mock_thread.call_args[1]['target']
            self.assertEqual(target, self.app.fetch_pages_thread)
            self.assertEqual(args[0], "test-project")
            
            # Manually run the target
            self.app.fetch_pages_thread("test-project")

        # Verify logic
        mock_get_pages.assert_called_with(self.app.redmine, "test-project")
        
        # Verify UI state (internal vars)
        self.assertIn("Home", self.app.page_vars)
        self.assertTrue(self.app.page_vars["Home"].get())

    @patch('wiki_extractor.run_extractor')
    def test_start_download(self, mock_run):
        # Setup state
        self.app.url_entry.insert(0, "http://fake.url")
        self.app.user_entry.insert(0, "user")
        self.app.pass_entry.insert(0, "pass")
        self.app.project_combo['values'] = ["Test Project (test-project)"]
        self.app.project_combo.set("Test Project (test-project)")
        
        var = tk.BooleanVar(value=True)
        self.app.page_vars = {"Home": var}

        # Trigger Download
        with patch('threading.Thread') as mock_thread:
            self.app.start_download()
            # Manually run target
            target = mock_thread.call_args[1]['target']
            args = mock_thread.call_args[1]['args']
            target(*args)

        # Verify run_extractor called with correct args
        mock_run.assert_called()
        call_args = mock_run.call_args
        self.assertEqual(call_args[0][0], "http://fake.url") # url
        self.assertEqual(call_args[0][2], "test-project") # project_id
        self.assertEqual(call_args[0][8], ["Home"]) # selected_pages
        self.assertEqual(call_args[0][9], True) # verify_ssl (default from UI)

if __name__ == '__main__':
    unittest.main()
